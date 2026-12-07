from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ml.workload_features import build_features, utc
from pipelines.intake_bts import intake
from pipelines.verify_import_safety import BASE, fixture
from pipelines.workload_intake import prepare, validate_calendar
from services.api.paths import ROOT


def calendar_fixture():
    days = []
    for offset in range(31):
        service = date(2025, 1, 1) + timedelta(days=offset)
        days.append({'service_date': service.isoformat(), 'window_start_utc': service.isoformat() + 'T00:00:00Z',
                     'window_end_utc': (service + timedelta(days=1)).isoformat() + 'T00:00:00Z'})
    return {'format': 'ain-origin-calendar-v1', 'data_kind': 'synthetic', 'airport': 'AAA', 'period': '2025-01',
            'source_ref': 'SYNTHETIC UTC calendar; no actual airport timezone claim', 'source_sha256': '1' * 64, 'days': days}


class WorkloadIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '.local'); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); archive = self.root / 'fixture.zip'
        rows = BASE + [['2025-01-02', 'XX', '4', 'AAA', 'BBB', '0900', '15', '3', '0', '0'],
                       ['2025-01-03', 'XX', '5', 'AAA', 'BBB', '0900', '', '', '0', '0']]
        fixture(archive, rows); accepted = intake(archive, self.root / 'intake', 2025, 1)
        self.run = self.root / 'intake' / 'accepted' / accepted['run_id']
        self.calendar = self.root / 'calendar.json'; self.calendar.write_text(json.dumps(calendar_fixture()), encoding='utf-8')
        self.pin = hashlib.sha256(self.calendar.read_bytes()).hexdigest()

    def prepare(self): return prepare(self.run, self.calendar, self.pin, self.root / 'new', synthetic=True)

    def test_receipt_archive_calendar_and_deduplicated_counts_bound(self):
        before = datetime.now(timezone.utc); record = self.prepare()
        result = json.loads((self.root / 'new/workload.json').read_bytes())
        self.assertEqual(record['rows_read'], 6); self.assertEqual(record['daily_observations'], 31)
        self.assertEqual(result['import_counts']['duplicate_rows'], 1)
        first, second, third = result['observations'][:3]
        self.assertEqual((first['completed_departures'], first['delayed_departures']), (1, 0))
        self.assertEqual((second['completed_departures'], second['delayed_departures']), (1, 1))
        self.assertFalse(third['coverage_complete'])
        self.assertEqual(result['provenance']['calendar_file_sha256'], self.pin)
        self.assertEqual((self.root / 'new/calendar.json').read_bytes(), self.calendar.read_bytes())
        self.assertEqual((self.root / 'new/receipt.json').read_bytes(), (self.run / 'receipt.json').read_bytes())
        self.assertGreaterEqual(utc(record['available_at_utc']), before)
        self.assertTrue(result['observations'][3]['coverage_complete'])
        self.assertFalse(result['calendar_authority_verified']); self.assertFalse(result['primary_database_accessed'])

    def test_retrospective_availability_prevents_past_forecast_leakage(self):
        self.prepare(); result = json.loads((self.root / 'new/workload.json').read_bytes())
        features = build_features(result['observations'], {'data_kind': 'synthetic', 'airport': 'AAA',
            'target_date': '2025-01-10', 'target_start_utc': '2025-01-10T00:00:00Z', 'issued_at_utc': '2025-01-09T23:00:00Z'})
        self.assertEqual(features['features']['closed_history_days'], 0)
        self.assertEqual(features['lineage'], []); self.assertIsNone(features['features']['closed_days_2_to_8_mean'])

    def test_calendar_hash_and_scope_mismatch_refused_before_output(self):
        with self.assertRaises(ValueError): prepare(self.run, self.calendar, '0' * 64, self.root / 'new', synthetic=True)
        with self.assertRaises(ValueError): prepare(self.run, self.calendar, self.pin, self.root / 'new', synthetic=False)
        self.assertFalse((self.root / 'new').exists())

    def test_incomplete_overlapping_and_shifted_calendar_refused(self):
        for kind in ('missing', 'overlap', 'shift', 'scope'):
            value = calendar_fixture()
            if kind == 'missing': value['days'].pop()
            elif kind == 'overlap': value['days'][1]['window_start_utc'] = '2025-01-01T23:00:00Z'
            elif kind == 'shift': value['days'][0]['service_date'] = '2025-01-02'
            else: value['data_kind'] = 'historical_us_research'
            with self.assertRaises(ValueError): validate_calendar(value, '2025-01', True)

    def test_tampered_archive_and_existing_output_refused(self):
        self.prepare(); original = (self.root / 'new/workload.json').read_bytes()
        with self.assertRaises(ValueError): self.prepare()
        self.assertEqual((self.root / 'new/workload.json').read_bytes(), original)
        archive = self.run / 'archive.zip'; archive.write_bytes(archive.read_bytes() + b'tampered')
        with self.assertRaises(ValueError): prepare(self.run, self.calendar, self.pin, self.root / 'second', synthetic=True)
        self.assertFalse((self.root / 'second').exists())

    def test_changed_metadata_during_import_prevents_final_publication(self):
        from pipelines.workload_intake import import_archive
        def changed(*args, **kwargs):
            result = import_archive(*args, **kwargs)
            self.calendar.write_bytes(self.calendar.read_bytes() + b'\n')
            return result
        with patch('pipelines.workload_intake.import_archive', side_effect=changed):
            with self.assertRaises(ValueError): self.prepare()
        self.assertFalse((self.root / 'new/workload.json').exists())
