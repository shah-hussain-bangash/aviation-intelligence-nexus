"""Source-bound descriptive daily/weekday workload analysis; no forecasting or model fitting."""
import argparse
import calendar
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re

from pipelines.synthetic_ingestion import host
from rag.semantic_review import ROOT, canonical, new_output, require
from services.api.workload import load_workload

COUNTS = ('reported_records', 'observed_completed_departures', 'delayed_departures', 'completed_missing_delay')
WEEKDAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
BOOTSTRAP_REPLICATES = 1000
BOOTSTRAP_SEED = 42
MIN_BOOTSTRAP_DAYS = 7


def day_cluster_interval(rows):
    eligible = [row for row in rows if row['eligible']]
    count = len(eligible)
    base = {'method': 'service_date_cluster_percentile_bootstrap', 'cluster_unit': 'eligible_service_date',
        'eligible_day_clusters': count, 'replicates': BOOTSTRAP_REPLICATES, 'seed': BOOTSTRAP_SEED,
        'percentile_range': [2.5, 97.5], 'lower': None, 'upper': None,
        'population_or_significance_claim': False}
    if count < MIN_BOOTSTRAP_DAYS:
        return {**base, 'status': 'insufficient_day_clusters',
            'minimum_day_clusters': MIN_BOOTSTRAP_DAYS}
    # A fixed xorshift32 stream is also implemented in the browser so it can
    # independently reproduce this bounded summary from the displayed dates.
    state = BOOTSTRAP_SEED
    rates = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = []
        for _ in range(count):
            state ^= (state << 13) & 0xFFFFFFFF; state &= 0xFFFFFFFF
            state ^= state >> 17; state &= 0xFFFFFFFF
            state ^= (state << 5) & 0xFFFFFFFF; state &= 0xFFFFFFFF
            sample.append(eligible[(state * count) // 0x100000000])
        denominator = sum(row['observed_completed_departures'] for row in sample)
        numerator = sum(row['delayed_departures'] for row in sample)
        rates.append(numerator / denominator)
    rates.sort()

    def quantile(probability):
        position = (len(rates) - 1) * probability
        lower = math.floor(position)
        upper = math.ceil(position)
        fraction = position - lower
        return rates[lower] * (1 - fraction) + rates[upper] * fraction

    return {**base, 'status': 'estimated', 'minimum_day_clusters': MIN_BOOTSTRAP_DAYS,
        'lower': quantile(0.025), 'upper': quantile(0.975)}


def analyze(view):
    require(isinstance(view, dict) and view.get('format') == 'ain-workload-view-v1'
            and view.get('data_kind') in ('synthetic', 'historical_us_research'), 'Labelled workload view required')
    require(view.get('retrospective_only') is True and all(view.get(key) is False for key in
        ('forecast_performance_evaluated', 'receipt_authenticated', 'calendar_authority_verified', 'source_rights_verified', 'primary_database_checked', 'production_ready')),
        'Research scope changed')
    require('admin_evidence' not in view, 'Non-admin workload projection required')
    require(view.get('coverage_scope') == 'complete_selected_archive_reporting_carrier_subset_not_all_airport_operations'
            and view.get('availability_basis') == 'local_snapshot_scan_completion_not_historical_publication', 'Recorded coverage/availability required')
    require(isinstance(view.get('period'), str) and re.fullmatch(r'\d{4}-\d{2}', view['period'])
            and isinstance(view.get('airport'), str) and re.fullmatch('[A-Z]{3}', view['airport']), 'Origin/month required')
    year, month = map(int, view['period'].split('-')); require(1900 <= year <= 2099 and 1 <= month <= 12, 'Supported month required')
    days = calendar.monthrange(year, month)[1]; rows = view.get('daily')
    require(isinstance(rows, list) and len(rows) == days, 'Full ordered month required')
    source = view.get('source')
    require(isinstance(source, dict) and set(source) == {'run_id', 'archive_sha256', 'receipt_sha256', 'calendar_file_sha256', 'declared_source_url'}
            and isinstance(source.get('run_id'), str) and re.fullmatch('[a-f0-9]{32}', source['run_id']), 'Intake identity required')
    require(source['declared_source_url'] == f'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_{month}.zip', 'Declared monthly source required')
    for key in ('archive_sha256', 'receipt_sha256', 'calendar_file_sha256'):
        require(isinstance(source.get(key), str) and re.fullmatch('[a-f0-9]{64}', source[key]), 'Source digest required')
    daily = []; totals = dict.fromkeys(COUNTS, 0)
    for index, row in enumerate(rows, 1):
        require(isinstance(row, dict) and row.get('service_date') == date(year, month, index).isoformat()
                and type(row.get('coverage_complete')) is bool, 'Ordered daily coverage required')
        for key in COUNTS:
            require(type(row.get(key)) is int and 0 <= row[key] <= 5_000_000, 'Bounded integer counts required')
            totals[key] += row[key]
        require(row['delayed_departures'] <= row['observed_completed_departures']
                and row['observed_completed_departures'] + row['completed_missing_delay'] <= row['reported_records']
                and row['coverage_complete'] == (row['completed_missing_delay'] == 0), 'Daily counts inconsistent')
        reason = 'incomplete_coverage' if not row['coverage_complete'] else 'no_observed_completed_departures' if row['observed_completed_departures'] == 0 else None
        daily.append({**{key: row[key] for key in ('service_date', *COUNTS)},
            'weekday': WEEKDAYS[date(year, month, index).weekday()], 'eligible': reason is None,
            'exclusion_reason': reason,
            'delay_fraction': row['delayed_departures'] / row['observed_completed_departures'] if reason is None else None})
    require(isinstance(view.get('totals'), dict) and all(type(view['totals'].get(key)) is int for key in COUNTS)
            and view['totals'] == totals, 'Monthly totals inconsistent')
    def cohort(values):
        eligible = [row for row in values if row['eligible']]
        completed = sum(row['observed_completed_departures'] for row in eligible)
        delayed = sum(row['delayed_departures'] for row in eligible)
        return {'calendar_days': len(values), 'eligible_days': len(eligible), 'excluded_days': len(values) - len(eligible),
            'observed_completed_departures': completed, 'delayed_departures': delayed,
            'pooled_delay_fraction': delayed / completed if completed else None,
            'mean_daily_delay_fraction': sum(row['delay_fraction'] for row in eligible) / len(eligible) if eligible else None}
    eligible = [row for row in daily if row['eligible']]
    # Calendar order makes equal-valued rankings deterministically select the earlier day.
    highest_count = max(eligible, key=lambda row: row['delayed_departures']) if eligible else None
    highest_rate = max(eligible, key=lambda row: row['delay_fraction']) if eligible else None
    return {'format': 'ain-workload-descriptive-profile-v1', 'data_kind': view['data_kind'],
        'airport': view['airport'], 'period': view['period'],
        'source_view_sha256': hashlib.sha256(canonical(view)).hexdigest(), 'source': dict(source),
        'coverage_scope': view['coverage_scope'], 'availability_basis': view['availability_basis'],
        'retrospective_only': True, 'receipt_authenticated': False, 'calendar_authority_verified': False, 'source_rights_verified': False,
        'cohort_policy': 'complete_archive_days_with_positive_observed_completed_denominator',
        'overall': cohort(daily), 'overall_delay_fraction_interval': day_cluster_interval(daily),
        'weekdays': [{'weekday': label, **cohort([row for row in daily if row['weekday'] == label])} for label in WEEKDAYS],
        'highest_delayed_count_day': dict(highest_count) if highest_count else None,
        'highest_delay_fraction_day': dict(highest_rate) if highest_rate else None, 'daily': daily,
        'analysis_kind': 'descriptive_counts_and_rates', 'model_fitted': False,
        'forecast_performance_evaluated': False, 'causal_effect_estimated': False, 'production_ready': False,
        'limitations': ['Observed reporting-carrier archive subset; not every airport operation.',
            'Incomplete days and zero completed-flight denominators are excluded from rates, never zero-filled.',
            'Pooled flight-weighted rate and unweighted mean daily rate have different denominators.',
            'The overall interval resamples whole eligible dates and describes day-cluster variation in this selected month; it is not population coverage or a significance test.',
            'Weekday cohorts have unequal volume and few days; no causal or statistical-significance claim.',
            'No uncertainty calibration, future forecast, operational recommendation or airline approval.']}


def prepare(state, output):
    host(); view = load_workload(state, 'researcher'); result = analyze(view)
    target = new_output(output); target.mkdir(exist_ok=False)
    for name, value in [('source-view.json', view), ('profile.json', result)]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': result['data_kind'], 'airport': result['airport'],
        'eligible_days': result['overall']['eligible_days'], 'model_fitted': False, 'production_ready': False}


def load_prepared_intake(prepared_intake):
    """Project a prepared workload intake without opening its research database or raw archive."""
    host()
    from pipelines.synthetic_ingestion import local
    from services.api.workload import project
    source = local(prepared_intake)
    require(source.is_relative_to(ROOT / '.local') and source.is_dir(), 'Private prepared intake required')
    def exact_text(name):
        path = source / name
        require(not path.is_symlink() and path.is_file(), 'Prepared intake file unavailable')
        raw = path.read_bytes()
        require(len(raw) <= 64000, 'Prepared intake metadata exceeds its bound')
        return raw.decode('utf-8')
    view = project({'format': 'ain-workload-snapshot-v1', 'workload_text': exact_text('workload.json'),
        'receipt_text': exact_text('receipt.json'), 'calendar_text': exact_text('calendar.json')}, 'researcher')
    return view


def prepare_intake(prepared_intake, output):
    view = load_prepared_intake(prepared_intake)
    result = analyze(view)
    target = new_output(output); target.mkdir(exist_ok=False)
    for name, value in [('source-view.json', view), ('profile.json', result)]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    interval = result['overall_delay_fraction_interval']
    return {'output': str(target), 'data_kind': result['data_kind'], 'airport': result['airport'],
        'period': result['period'], 'eligible_days': result['overall']['eligible_days'],
        'pooled_delay_fraction': result['overall']['pooled_delay_fraction'],
        'interval_status': interval['status'], 'interval_lower': interval['lower'], 'interval_upper': interval['upper'],
        'replicates': interval['replicates'], 'seed': interval['seed'], 'model_fitted': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--state', type=Path, help='State with a fixed workload-dashboard snapshot')
    source.add_argument('--prepared-intake', type=Path, help='Private receipt-bound workload intake directory')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.state, args.output) if args.state else prepare_intake(args.prepared_intake, args.output)
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
