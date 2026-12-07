"""Create source-bound descriptive workload review candidates; no anomaly claims."""
import argparse
import hashlib
import json
from pathlib import Path

from ml.workload_profile import analyze as analyze_profile
from pipelines.synthetic_ingestion import host
from rag.semantic_review import canonical, new_output

MINIMUM_DAYS = 20
METRICS = ('delay_fraction', 'delayed_departures', 'observed_completed_departures')


def quartile(values, fraction):
    """Linear interpolation between sorted observations (inclusive quantiles)."""
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def analyze(view):
    profile = analyze_profile(view)
    eligible = [row for row in profile['daily'] if row['eligible']]
    metrics = {}
    candidates = []
    for name in METRICS:
        values = [row[name] for row in eligible]
        if len(values) < MINIMUM_DAYS:
            metrics[name] = {'status': 'insufficient_days', 'eligible_days': len(values),
                'minimum_days': MINIMUM_DAYS, 'q1': None, 'q3': None, 'iqr': None,
                'lower_fence': None, 'upper_fence': None}
            continue
        q1 = quartile(values, .25); q3 = quartile(values, .75); spread = q3 - q1
        if spread == 0:
            metrics[name] = {'status': 'zero_interquartile_range', 'eligible_days': len(values),
                'minimum_days': MINIMUM_DAYS, 'q1': q1, 'q3': q3, 'iqr': spread,
                'lower_fence': None, 'upper_fence': None}
            continue
        lower = q1 - 1.5 * spread; upper = q3 + 1.5 * spread
        metrics[name] = {'status': 'evaluated', 'eligible_days': len(values),
            'minimum_days': MINIMUM_DAYS, 'q1': q1, 'q3': q3, 'iqr': spread,
            'lower_fence': lower, 'upper_fence': upper}
        for row in eligible:
            value = row[name]
            if value < lower or value > upper:
                candidates.append({'service_date': row['service_date'], 'weekday': row['weekday'],
                    'metric': name, 'observed_value': value,
                    'direction': 'below_descriptive_fence' if value < lower else 'above_descriptive_fence',
                    'eligible_days': len(values), 'lower_fence': lower, 'upper_fence': upper,
                    'observed_completed_departures': row['observed_completed_departures'],
                    'coverage_complete': True})
    candidates.sort(key=lambda row: (row['service_date'], row['metric']))
    source_sha = hashlib.sha256(canonical(view)).hexdigest()
    return {'format': 'ain-workload-review-signals-v1', 'data_kind': profile['data_kind'],
        'airport': profile['airport'], 'period': profile['period'], 'source_view_sha256': source_sha,
        'source': dict(profile['source']), 'analysis_kind': 'retrospective_descriptive_review_candidates',
        'method': {'name': 'Tukey 1.5xIQR fences', 'quantiles': 'linear interpolation, inclusive sample',
            'minimum_eligible_days_per_metric': MINIMUM_DAYS, 'metrics': metrics},
        'candidates': candidates, 'candidate_count': len(candidates),
        'interpretation': 'A candidate marks an observed value outside a retrospective descriptive fence for analyst review only.',
        'retrospective_only': True, 'model_fitted': False, 'forecast_performance_evaluated': False,
        'causal_effect_estimated': False, 'operational_anomaly_classified': False,
        'operational_recommendation': False, 'source_rights_verified': False,
        'receipt_authenticated': False, 'production_ready': False,
        'limitations': ['Candidate fences are not anomaly labels, forecasts, significance tests or causal findings.',
            'Values come from one historical reporting-carrier archive subset and local observation-time snapshot.',
            'Incomplete days and zero-denominator rates are excluded; samples may be small and seasonal.',
            'No operational use or action is authorized by this research diagnostic.']}


def prepare(source_view_path, output):
    host()
    source_path = Path(source_view_path)
    view = json.loads(source_path.read_text(encoding='utf-8'))
    result = analyze(view)
    target = new_output(output); target.mkdir(exist_ok=False)
    (target / 'review-signals.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': result['data_kind'], 'airport': result['airport'],
        'period': result['period'], 'candidate_count': result['candidate_count'],
        'source_view_sha256': result['source_view_sha256'], 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-view', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); print(json.dumps(prepare(args.source_view, args.output), indent=2))


if __name__ == '__main__':
    main()
