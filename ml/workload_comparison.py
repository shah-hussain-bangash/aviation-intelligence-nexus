"""Compare source-bound monthly workload cohorts; descriptive changes, no fitted trend."""
import argparse
import json
from pathlib import Path

from ml.workload_profile import analyze, load_prepared_intake
from pipelines.synthetic_ingestion import host
from rag.semantic_review import new_output, require
from services.api.workload import load_workload


def compare(views, reference_period=None):
    require(isinstance(views, list) and 2 <= len(views) <= 12, 'Two to twelve monthly views required')
    profiles = [analyze(view) for view in views]
    require(len({profile['airport'] for profile in profiles}) == len({profile['data_kind'] for profile in profiles}) == 1,
            'Same airport and data kind required')
    periods = [profile['period'] for profile in profiles]
    require(len(set(periods)) == len(periods) and len({profile['source']['archive_sha256'] for profile in profiles}) == len(profiles),
            'Duplicate period or reused archive identity refused')
    ordered = sorted(zip(profiles, views), key=lambda pair: pair[0]['period'])
    profiles, views = map(list, zip(*ordered))
    def ordinal(period):
        year, month = map(int, period.split('-')); return year * 12 + month - 1
    first, last = ordinal(profiles[0]['period']), ordinal(profiles[-1]['period'])
    require(last - first < 12, 'Comparison span exceeds twelve calendar months')
    reference_period = profiles[0]['period'] if reference_period is None else reference_period
    require(reference_period in periods, 'Reference period is not present')
    reference = next(profile for profile in profiles if profile['period'] == reference_period)
    baseline = reference['overall']['pooled_delay_fraction']; months = []
    for profile, view in zip(profiles, views):
        current = profile['overall']['pooled_delay_fraction']
        delta = current - baseline if current is not None and baseline is not None else None
        months.append({'period': profile['period'], 'source_view_sha256': profile['source_view_sha256'],
            'source': dict(profile['source']), 'reported_records': view['totals']['reported_records'],
            **profile['overall'], 'overall_delay_fraction_interval': profile['overall_delay_fraction_interval'],
            'delta_vs_reference_percentage_points': 100 * delta if delta is not None else None,
            'relative_change_vs_reference': delta / baseline if delta is not None and baseline > 0 else None})
    completed = sum(month['observed_completed_departures'] for month in months)
    delayed = sum(month['delayed_departures'] for month in months)
    missing = [f'{value // 12:04d}-{value % 12 + 1:02d}' for value in range(first, last + 1)
               if f'{value // 12:04d}-{value % 12 + 1:02d}' not in periods]
    return {'format': 'ain-workload-monthly-comparison-v1', 'airport': profiles[0]['airport'],
        'data_kind': profiles[0]['data_kind'], 'reference_period': reference_period,
        'first_period': profiles[0]['period'], 'last_period': profiles[-1]['period'], 'missing_periods': missing,
        'months': months, 'aggregate': {'reported_records': sum(month['reported_records'] for month in months),
            'calendar_days': sum(month['calendar_days'] for month in months),
            'eligible_days': sum(month['eligible_days'] for month in months),
            'excluded_days': sum(month['excluded_days'] for month in months),
            'eligible_observed_completed_departures': completed, 'eligible_delayed_departures': delayed,
            'pooled_delay_fraction': delayed / completed if completed else None},
        'comparison_kind': 'observed_monthly_cohort_changes', 'retrospective_only': True,
        'model_fitted': False, 'forecast_performance_evaluated': False, 'causal_effect_estimated': False,
        'source_rights_verified': False, 'calendar_authority_verified': False, 'receipt_authenticated': False,
        'production_ready': False, 'limitations': ['Each source covers its reported-carrier archive subset, not every airport operation.',
            'Month length, flight volume, traffic mix and reporting coverage can differ.',
            'Rates exclude incomplete days and empty completed-flight denominators; exclusions are shown per month.',
            'Each monthly date-resampling range describes variation among eligible dates in that selected month; ranges are not significance tests and do not establish a difference between months.',
            'Change is descriptive, not an improvement attribution, significance test, anomaly alert or future forecast.',
            'A zero/unavailable reference has no relative-change estimate; missing months are not interpolated.']}


def prepare(states, output, reference_period=None, prepared_intakes=None):
    host(); prepared_intakes = [] if prepared_intakes is None else prepared_intakes
    require(isinstance(states, list) and isinstance(prepared_intakes, list)
            and 2 <= len(states) + len(prepared_intakes) <= 12, 'Two to twelve explicit workload sources required')
    views = [load_workload(state, 'researcher') for state in states]
    views.extend(load_prepared_intake(path) for path in prepared_intakes)
    result = compare(views, reference_period)
    target = new_output(output); target.mkdir(exist_ok=False)
    for name, value in [('source-views.json', sorted(views, key=lambda view: view['period'])), ('comparison.json', result)]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': result['data_kind'], 'airport': result['airport'],
        'months': len(result['months']), 'eligible_days': result['aggregate']['eligible_days'],
        'model_fitted': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, action='append', default=[], help='State with a fixed workload-dashboard snapshot')
    parser.add_argument('--prepared-intake', type=Path, action='append', default=[], help='Private receipt-bound workload intake directory')
    parser.add_argument('--reference-period'); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); print(json.dumps(prepare(args.state, args.output, args.reference_period, args.prepared_intake), indent=2))


if __name__ == '__main__': main()
