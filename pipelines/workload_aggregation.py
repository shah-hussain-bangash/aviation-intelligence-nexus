"""Synthetic flight-to-origin-day aggregation rehearsal; no real-data ingestion or fitting."""
import argparse
from datetime import timedelta
import hashlib
import json
from pathlib import Path

from ml.workload_features import build_features, day, synthetic_fixture, utc, validate_row
from pipelines.synthetic_ingestion import host
from rag.semantic_review import canonical, new_output, require

FLIGHT_FIELDS = {'flight_id', 'airport', 'service_date', 'departure_utc', 'available_at_utc',
                 'cancelled', 'diverted', 'departure_delay_minutes'}
WINDOW_FIELDS = {'data_kind', 'airport', 'service_date', 'window_start_utc', 'window_end_utc',
                 'available_at_utc', 'expected_records', 'coverage_complete', 'source_ref'}


def aggregate_synthetic(flights, windows):
    """Require explicit synthetic windows/coverage; never infer real source availability."""
    require(isinstance(flights, list) and len(flights) <= 100_000, 'Bounded flight list required')
    require(isinstance(windows, list) and 0 < len(windows) <= 10_000, 'Bounded daily windows required')
    grouped = {}; declared = {}; intervals = {}
    for window in windows:
        require(isinstance(window, dict) and set(window) == WINDOW_FIELDS, 'Window fields changed')
        require(window['data_kind'] == 'synthetic', 'Only synthetic aggregation is authorized here')
        probe = {key: value for key, value in window.items() if key != 'expected_records'}
        probe.update(completed_departures=0, delayed_departures=0, source_sha256='0' * 64)
        service, start, end, available = validate_row(probe)
        require(type(window['expected_records']) is int and 0 <= window['expected_records'] <= 100_000,
                'Explicit expected record count required')
        key = (window['airport'], service)
        require(key not in declared, 'Duplicate daily window')
        declared[key] = window; grouped[key] = []
        intervals.setdefault(key[0], []).append((service, start, end))
    for values in intervals.values():
        values.sort()
        require(all(a[2] <= b[1] for a, b in zip(values, values[1:])), 'Overlapping daily windows')
    ids = set()
    for flight in flights:
        require(isinstance(flight, dict) and set(flight) == FLIGHT_FIELDS, 'Flight fields changed')
        identifier = flight['flight_id']
        require(isinstance(identifier, str) and 1 <= len(identifier) <= 80
                and identifier.isascii() and all(c.isalnum() or c in '-_' for c in identifier), 'Stable flight ID required')
        require(identifier not in ids, 'Duplicate flight ID'); ids.add(identifier)
        require(isinstance(flight['airport'], str), 'Declared airport required')
        key = (flight['airport'], day(flight['service_date']))
        require(key in declared, 'Flight has no declared daily window')
        window = declared[key]
        departure = utc(flight['departure_utc']); available = utc(flight['available_at_utc'])
        require(utc(window['window_start_utc']) <= departure < utc(window['window_end_utc']),
                'Flight outside its service-day window')
        require(departure <= available <= utc(window['available_at_utc']), 'Invalid source availability order')
        require(type(flight['cancelled']) is bool and type(flight['diverted']) is bool, 'Explicit flight disposition required')
        delay = flight['departure_delay_minutes']
        require(delay is None or type(delay) is int and -1440 <= delay <= 10080, 'Integer delay minutes or missing required')
        grouped[key].append(flight)
    observations = []; quality = []
    for key, window in sorted(declared.items()):
        rows = sorted(grouped[key], key=lambda value: value['flight_id'])
        require(len(rows) <= window['expected_records'], 'More records than declared coverage')
        completed = [row for row in rows if not row['cancelled'] and not row['diverted']]
        missing = sum(row['departure_delay_minutes'] is None for row in completed)
        known = [row for row in completed if row['departure_delay_minutes'] is not None]
        complete = window['coverage_complete'] and len(rows) == window['expected_records'] and not missing
        row = {name: value for name, value in window.items() if name != 'expected_records'}
        row.update(completed_departures=len(known),
                   delayed_departures=sum(value['departure_delay_minutes'] >= 15 for value in known),
                   coverage_complete=complete,
                   source_sha256=hashlib.sha256(canonical({'window': window, 'flights': rows})).hexdigest())
        validate_row(row); observations.append(row)
        quality.append({'airport': key[0], 'service_date': key[1].isoformat(), 'observed_records': len(rows),
                        'expected_records': window['expected_records'], 'cancelled_records': sum(r['cancelled'] for r in rows),
                        'diverted_records': sum(r['diverted'] for r in rows),
                        'completed_missing_delay': missing, 'coverage_complete': complete})
    return {'format': 'ain-synthetic-workload-aggregation-v1', 'data_kind': 'synthetic',
            'observations': observations, 'quality': quality, 'source_authenticated': False,
            'real_data_consumed': False, 'model_fitted': False, 'production_ready': False}


def flight_fixture():
    source = synthetic_fixture(); flights = []; windows = []
    for observation in source['observations']:
        offset = observation['delayed_departures']
        window = {name: value for name, value in observation.items()
                  if name not in ('completed_departures', 'delayed_departures', 'source_sha256')}
        window.update(expected_records=12, source_ref='SYNTHETIC flight batch ' + observation['service_date'])
        windows.append(window)
        for index in range(12):
            flights.append({'flight_id': observation['service_date'] + '-' + str(index), 'airport': 'AAA',
                            'service_date': observation['service_date'],
                            'departure_utc': (utc(observation['window_start_utc']) + timedelta(hours=12)).strftime('%Y-%m-%dT%H:%M:%SZ'),
                            'available_at_utc': observation['available_at_utc'],
                            'cancelled': index == 10, 'diverted': index == 11,
                            'departure_delay_minutes': None if index >= 10 else 15 if index < offset else 14})
    return {'flights': flights, 'windows': windows, 'request': source['request']}


def prepare_fixture(output):
    host(); fixture = flight_fixture()
    aggregated = aggregate_synthetic(fixture['flights'], fixture['windows'])
    features = build_features(aggregated['observations'], fixture['request'])
    target = new_output(output); target.mkdir(exist_ok=False)
    for name, value in [('flights.json', fixture), ('aggregation.json', aggregated), ('features.json', features)]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': 'synthetic', 'flight_records': len(fixture['flights']),
            'daily_observations': len(aggregated['observations']), 'model_fitted': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--synthetic-fixture', action='store_true', required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    print(json.dumps(prepare_fixture(args.output), indent=2))


if __name__ == '__main__': main()
