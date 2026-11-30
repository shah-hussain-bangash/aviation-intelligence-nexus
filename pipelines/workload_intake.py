"""Receipt-bound monthly BTS workload counts in a new private research state."""
import argparse
import calendar
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from ml.workload_features import day, utc, validate_row
from pipelines.batch_lineage import read_receipt
from pipelines.import_bts import import_archive
from pipelines.synthetic_ingestion import host
from pipelines.verify_intake import verify_run
from rag.semantic_review import canonical, new_output, require


def validate_calendar(value, period, synthetic):
    fields = {'format', 'data_kind', 'airport', 'period', 'source_ref', 'source_sha256', 'days'}
    kind = 'synthetic' if synthetic else 'historical_us_research'
    require(isinstance(value, dict) and set(value) == fields and value['format'] == 'ain-origin-calendar-v1', 'Calendar format changed')
    require(value['data_kind'] == kind and value['period'] == period, 'Calendar source scope or period mismatch')
    require(isinstance(value['airport'], str) and re.fullmatch('[A-Z]{3}', value['airport']), 'Airport required')
    require(isinstance(value['source_ref'], str) and 1 <= len(value['source_ref']) <= 200
            and isinstance(value['source_sha256'], str) and re.fullmatch('[a-f0-9]{64}', value['source_sha256']), 'Declared calendar provenance required')
    year, month = map(int, period.split('-')); count = calendar.monthrange(year, month)[1]
    require(isinstance(value['days'], list) and len(value['days']) == count, 'Complete month calendar required')
    previous = None
    for offset, window in enumerate(value['days'], 1):
        require(isinstance(window, dict) and set(window) == {'service_date', 'window_start_utc', 'window_end_utc'}, 'Calendar day fields changed')
        service = day(window['service_date']); start = utc(window['window_start_utc']); end = utc(window['window_end_utc'])
        require(service == date(year, month, offset) and abs((start.date() - service).days) <= 1
                and timedelta(hours=23) <= end - start <= timedelta(hours=25), 'Invalid calendar day window')
        require(previous is None or previous == start, 'Calendar windows must be contiguous')
        previous = end
    return value


def prepare(run, calendar_file, calendar_sha256, output, *, synthetic):
    host(); require(type(synthetic) is bool, 'Explicit data scope required')
    require(isinstance(calendar_sha256, str) and re.fullmatch('[a-f0-9]{64}', calendar_sha256), 'Calendar content pin required')
    run = Path(run); calendar_file = Path(calendar_file)
    receipt_bytes = read_receipt(run / 'receipt.json'); verified = verify_run(run)
    require(verified['disposition'] == 'accepted', 'Accepted intake required')
    calendar_bytes = read_receipt(calendar_file)
    require(hashlib.sha256(calendar_bytes).hexdigest() == calendar_sha256, 'Calendar content mismatch')
    source_calendar = validate_calendar(json.loads(calendar_bytes), verified['declared_period'], synthetic)
    require(utc(source_calendar['days'][-1]['window_end_utc']) <= datetime.now(timezone.utc), 'Only closed historical months supported')
    target = new_output(output); target.mkdir(exist_ok=False)
    year, month = map(int, verified['declared_period'].split('-'))
    # A fresh explicit path is mandatory; never select the application database.
    scratch = target / 'research.sqlite3'
    imported = import_archive(run / 'archive.zip', scratch, year, month, synthetic=synthetic,
                              expected_sha256=verified['archive_sha256'])
    receipt = json.loads(receipt_bytes)
    require(imported['rows_read'] == verified['declared_rows_read']
            and imported['rows_inserted'] == receipt['unique_identities']
            and imported['duplicate_rows'] == receipt['identical_duplicates'], 'Import and preflight counts differ')
    require(read_receipt(run / 'receipt.json') == receipt_bytes and read_receipt(calendar_file) == calendar_bytes,
            'Input metadata changed during preparation')
    with closing(sqlite3.connect(scratch.as_uri() + '?mode=ro', uri=True)) as db:
        raw = db.execute('''SELECT flight_date, COUNT(*),
            SUM(CASE WHEN cancelled=0 AND diverted=0 AND departure_delay_minutes IS NOT NULL THEN 1 ELSE 0 END),
            SUM(CASE WHEN cancelled=0 AND diverted=0 AND departure_delay_minutes>=15 THEN 1 ELSE 0 END),
            SUM(CASE WHEN cancelled=0 AND diverted=0 AND departure_delay_minutes IS NULL THEN 1 ELSE 0 END)
            FROM flights WHERE origin=? GROUP BY flight_date''', (source_calendar['airport'],)).fetchall()
    counts = {row[0]: row[1:] for row in raw}
    # Observation time after the local snapshot scan, never a historical release/flight timestamp.
    available = (datetime.now(timezone.utc) + timedelta(seconds=1)).replace(microsecond=0).strftime('%Y-%m-%dT%H:%M:%SZ')
    provenance = {'run_id': verified['run_id'], 'archive_sha256': verified['archive_sha256'],
                  'receipt_sha256': hashlib.sha256(receipt_bytes).hexdigest(), 'calendar_file_sha256': calendar_sha256}
    observations = []; quality = []
    for window in source_calendar['days']:
        records, completed, delayed, missing = counts.get(window['service_date'], (0, 0, 0, 0))
        row = {'data_kind': source_calendar['data_kind'], 'airport': source_calendar['airport'], **window,
               'available_at_utc': available, 'completed_departures': completed, 'delayed_departures': delayed,
               'coverage_complete': not missing, 'source_ref': 'BTS_RESEARCH_INTAKE:' + verified['run_id']}
        row['source_sha256'] = hashlib.sha256(canonical({'provenance': provenance, 'observation': row})).hexdigest()
        validate_row(row); observations.append(row)
        quality.append({'service_date': window['service_date'], 'unique_reported_records': records,
                        'completed_missing_delay': missing, 'coverage_complete': not missing})
    result = {'format': 'ain-intake-workload-v1', 'data_kind': source_calendar['data_kind'],
              'provenance': provenance, 'declared_source_url': receipt['declared_source_url'],
              'availability_basis': 'local_snapshot_scan_completion_not_historical_publication',
              'observations': observations, 'quality': quality, 'import_counts': imported,
              'coverage_scope': 'complete_selected_archive_reporting_carrier_subset_not_all_airport_operations',
              'calendar_authority_verified': False, 'receipt_authenticated': False, 'source_rights_verified': False,
              'primary_database_accessed': False, 'training_performed': False, 'production_ready': False}
    (target / 'receipt.json').write_bytes(receipt_bytes)
    (target / 'calendar.json').write_bytes(calendar_bytes)
    with (target / 'workload.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    return {'output': str(target), 'data_kind': result['data_kind'], 'daily_observations': len(observations),
            'rows_read': imported['rows_read'], 'available_at_utc': available,
            'primary_database_accessed': False, 'training_performed': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path); parser.add_argument('--calendar', type=Path, required=True)
    parser.add_argument('--calendar-sha256', required=True); parser.add_argument('--output', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--synthetic', action='store_true'); mode.add_argument('--historical-research', action='store_true')
    args = parser.parse_args()
    print(json.dumps(prepare(args.run, args.calendar, args.calendar_sha256, args.output, synthetic=args.synthetic), indent=2))


if __name__ == '__main__': main()
