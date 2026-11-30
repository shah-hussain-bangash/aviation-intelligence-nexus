from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest

from ml.workload_features import utc
from pipelines.workload_calendar import generate, midnight_utc, prepare, read_zone
from services.api.paths import ROOT


def synthetic_tzif(transitions=(), offsets=((0, 0),)):
    # Deliberately generated TZif v1 rules; not an actual IANA release or airport mapping.
    header = b'TZif\0' + b'\0' * 15 + struct.pack('>6I', 0, 0, 0, len(transitions), len(offsets), 4)
    return (header + b''.join(struct.pack('>i', epoch) for epoch, _ in transitions)
            + bytes(index for _, index in transitions)
            + b''.join(struct.pack('>iBB', seconds, dst, 0) for seconds, dst in offsets) + b'SYN\0')


def mapping_fixture():
    return {'format': 'ain-airport-timezone-v1', 'data_kind': 'synthetic', 'airport': 'AAA',
            'timezone': 'Synthetic/Test', 'source_ref': 'SYNTHETIC mapping, no airport authority', 'source_sha256': '1' * 64}


class WorkloadCalendarTests(unittest.TestCase):
    def test_fixed_offset_and_leap_month_are_contiguous(self):
        result = generate(mapping_fixture(), synthetic_tzif(offsets=((14400, 0),)), '2024-02')
        days = result['calendar']['days']; self.assertEqual(len(days), 29)
        self.assertEqual(days[0]['window_start_utc'], '2024-01-31T20:00:00Z')
        self.assertTrue(all(a['window_end_utc'] == b['window_start_utc'] for a, b in zip(days, days[1:])))

    def test_spring_and_autumn_transitions_produce_23_and_25_hour_days(self):
        epoch = lambda text: int(datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp())
        rules = synthetic_tzif(((epoch('2025-03-09T07:00:00'), 1), (epoch('2025-11-02T06:00:00'), 0)), ((-18000, 0), (-14400, 1)))
        for period, index, expected in [('2025-03', 8, 23), ('2025-11', 1, 25)]:
            day = generate(mapping_fixture(), rules, period)['calendar']['days'][index]
            self.assertEqual((utc(day['window_end_utc']) - utc(day['window_start_utc'])).total_seconds() / 3600, expected)

    def test_ambiguous_or_missing_midnight_requires_review(self):
        for seconds in (3600, -3600):
            transition = int(datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp())
            # A backward transition at 00:30 makes 00:00 occur twice.
            if seconds < 0: transition += 1800
            zone = read_zone(synthetic_tzif(((transition, 1),), ((0, 0), (seconds, 0))), 'Synthetic/Test')
            with self.assertRaises(ValueError): midnight_utc(datetime(2025, 1, 1).date(), zone)

    def test_content_identity_changes_with_mapping_or_timezone_rules(self):
        mapping = mapping_fixture(); before = generate(mapping, synthetic_tzif(), '2025-01')
        mapping['source_ref'] += ' changed'
        self.assertNotEqual(before['calendar']['source_sha256'], generate(mapping, synthetic_tzif(), '2025-01')['calendar']['source_sha256'])
        self.assertFalse(before['evidence']['mapping_authority_verified'])

    def test_bad_scope_key_period_and_tzif_counts_refused(self):
        for mutation in ({'data_kind': 'operational'}, {'timezone': '../New_York'}):
            mapping = mapping_fixture(); mapping.update(mutation)
            with self.assertRaises(ValueError): generate(mapping, synthetic_tzif(), '2025-01')
        for period in ('2025-13', '0001-01', '2025-1'):
            with self.assertRaises(ValueError): generate(mapping_fixture(), synthetic_tzif(), period)
        for raw in (b'not TZif', b'TZif\0' + b'\0' * 15 + struct.pack('>6I', 0, 0, 0, 2**31, 1, 4)):
            with self.assertRaises(ValueError): generate(mapping_fixture(), raw, '2025-01')

    def test_pinned_export_preserves_inputs_and_refuses_wrong_pin_or_overwrite(self):
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            root = Path(folder); mapping = root / 'mapping.json'; tzif = root / 'zone.tzif'
            mapping.write_text(json.dumps(mapping_fixture()), encoding='utf-8'); tzif.write_bytes(synthetic_tzif())
            pin = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaises(ValueError): prepare(mapping, '0' * 64, tzif, pin(tzif), '2025-01', root / 'wrong')
            self.assertFalse((root / 'wrong').exists())
            output = root / 'new'; record = prepare(mapping, pin(mapping), tzif, pin(tzif), '2025-01', output)
            self.assertEqual(pin(output / 'calendar.json'), record['calendar_file_sha256'])
            self.assertEqual((output / 'timezone.tzif').read_bytes(), tzif.read_bytes())
            with self.assertRaises(ValueError): prepare(mapping, pin(mapping), tzif, pin(tzif), '2025-01', output)
