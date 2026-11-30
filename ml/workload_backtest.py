"""Chronological baseline rehearsal on explicitly synthetic daily workload only."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path

from ml.workload_features import build_features, day, utc, validate_row
from pipelines.synthetic_ingestion import host
from rag.semantic_review import canonical, new_output, require

BASELINES = ('two_days_ago_count', 'same_weekday_last_week_count', 'closed_days_2_to_8_mean')


def metrics(pairs):
    if not pairs: return {'records': 0, 'mae': None, 'rmse': None, 'bias': None, 'wape': None}
    errors = [predicted - actual for actual, predicted in pairs]
    absolute = sum(abs(value) for value in errors); total = sum(actual for actual, _ in pairs)
    return {'records': len(pairs), 'mae': absolute / len(pairs),
            'rmse': math.sqrt(sum(value * value for value in errors) / len(pairs)),
            'bias': sum(errors) / len(pairs), 'wape': absolute / total if total else None}


def evaluate_synthetic(observations, requests, *, test_start, scored_at_utc):
    """Common eligible cohorts; no fitting, tuning, operational or real holdout claims."""
    boundary = day(test_start); scored = utc(scored_at_utc)
    require(isinstance(observations, list) and 0 < len(observations) <= 10_000, 'Bounded observations required')
    require(isinstance(requests, list) and 0 < len(requests) <= 366, 'Bounded forecast requests required')
    indexed = {}
    for row in observations:
        validate_row(row)
        require(row['data_kind'] == 'synthetic', 'Only synthetic baseline rehearsal is supported')
        key = (row['airport'], row['service_date'])
        require(key not in indexed, 'Duplicate target observation'); indexed[key] = row
    seen = set(); records = []; airport = None
    for request in requests:
        require(isinstance(request, dict) and request.get('data_kind') == 'synthetic', 'Synthetic request required')
        features = build_features(observations, request)
        if airport is None: airport = request['airport']
        require(request['airport'] == airport, 'Single airport cohort required')
        key = (request['airport'], request['target_date'])
        require(key not in seen, 'Duplicate forecast request'); seen.add(key)
        require(utc(request['issued_at_utc']) < scored, 'Scoring must follow forecast issue')
        target = indexed.get(key); reason = None
        if target is None: reason = 'target_missing'
        elif target['window_start_utc'] != request['target_start_utc']: reason = 'target_window_mismatch'
        elif not target['coverage_complete']: reason = 'target_incomplete'
        elif utc(target['available_at_utc']) > scored: reason = 'target_unavailable_at_scoring'
        predictions = dict(features['naive_baselines'])
        predictions['closed_days_2_to_8_mean'] = features['features']['closed_days_2_to_8_mean']
        if reason is None and any(value is None for value in predictions.values()): reason = 'history_incomplete'
        records.append({'airport': airport, 'target_date': request['target_date'],
                        'cohort': 'development' if day(request['target_date']) < boundary else 'test',
                        'feature_sha256': hashlib.sha256(canonical(features)).hexdigest(),
                        'target_row_sha256': hashlib.sha256(canonical(target)).hexdigest() if target is not None else None,
                        'predictions': predictions, 'actual': target['delayed_departures'] if reason is None else None,
                        'scored': reason is None, 'skip_reason': reason})
    records.sort(key=lambda row: row['target_date'])
    require({row['cohort'] for row in records} == {'development', 'test'}, 'Both chronological cohorts required')
    cohorts = {}
    for cohort in ('development', 'test'):
        rows = [row for row in records if row['cohort'] == cohort]; eligible = [row for row in rows if row['scored']]
        cohorts[cohort] = {'requested': len(rows), 'scored': len(eligible), 'skipped': len(rows) - len(eligible),
                           'baseline_metrics': {name: metrics([(row['actual'], row['predictions'][name]) for row in eligible]) for name in BASELINES}}
    return {'format': 'ain-synthetic-workload-baselines-v1', 'data_kind': 'synthetic',
            'test_start': test_start, 'scored_at_utc': scored_at_utc, 'cohort_policy': 'common_complete_history_and_target',
            'cohorts': cohorts, 'records': records, 'model_fitted': False, 'parameters_tuned': False,
            'real_data_consumed': False, 'real_holdout_evaluated': False, 'production_ready': False}


def synthetic_fixture():
    observations = []; requests = []; first = date(2025, 1, 1)
    def stamp(value): return value.strftime('%Y-%m-%dT%H:%M:%SZ')
    for index in range(42):
        service = first + timedelta(days=index)
        start = datetime.combine(service, datetime.min.time(), tzinfo=timezone.utc); end = start + timedelta(days=1)
        row = {'data_kind': 'synthetic', 'airport': 'AAA', 'service_date': service.isoformat(),
               'window_start_utc': stamp(start), 'window_end_utc': stamp(end), 'available_at_utc': stamp(end + timedelta(hours=2)),
               'completed_departures': 100, 'delayed_departures': (index * 11 + index // 5) % 31,
               'coverage_complete': True, 'source_ref': 'SYNTHETIC daily baseline fixture; invented UTC availability'}
        row['source_sha256'] = hashlib.sha256(canonical(row)).hexdigest(); observations.append(row)
        if index >= 8:
            requests.append({'data_kind': 'synthetic', 'airport': 'AAA', 'target_date': service.isoformat(),
                             'target_start_utc': stamp(start), 'issued_at_utc': stamp(start - timedelta(hours=1))})
    return {'observations': observations, 'requests': requests, 'test_start': '2025-01-29', 'scored_at_utc': '2025-02-12T03:00:00Z'}


def prepare_fixture(output):
    host(); fixture = synthetic_fixture(); result = evaluate_synthetic(**fixture)
    target = new_output(output); target.mkdir(exist_ok=False)
    for name, value in [('fixture.json', fixture), ('evaluation.json', result)]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': 'synthetic', 'requested': len(result['records']),
            'development_scored': result['cohorts']['development']['scored'], 'test_scored': result['cohorts']['test']['scored'],
            'model_fitted': False, 'real_holdout_evaluated': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--synthetic-fixture', action='store_true', required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    print(json.dumps(prepare_fixture(args.output), indent=2))


if __name__ == '__main__': main()
