"""Read-only, role-projected retained workload evidence; never open flight databases."""
import hashlib
import json
from pathlib import Path

from services.api.intake_overview import require


def project(envelope, role):
    # Lazy imports avoid the existing importer/main module cycle. No importer is run.
    from ml.workload_features import utc, validate_row
    from pipelines.verify_intake import validate
    from pipelines.workload_intake import validate_calendar
    from rag.semantic_review import canonical
    require(role in ('admin', 'researcher', 'viewer'))
    require(isinstance(envelope, dict) and set(envelope) == {'format', 'workload_text', 'receipt_text', 'calendar_text'})
    require(envelope['format'] == 'ain-workload-snapshot-v1')
    for key in ('workload_text', 'receipt_text', 'calendar_text'):
        require(isinstance(envelope[key], str) and len(envelope[key].encode()) <= 64000)
    value = json.loads(envelope['workload_text']); receipt = validate(json.loads(envelope['receipt_text']))
    calendar = json.loads(envelope['calendar_text'])
    require(isinstance(value, dict) and set(value) == {'format', 'data_kind', 'provenance', 'declared_source_url',
        'availability_basis', 'observations', 'quality', 'import_counts', 'coverage_scope', 'calendar_authority_verified',
        'receipt_authenticated', 'source_rights_verified', 'primary_database_accessed', 'training_performed', 'production_ready'})
    require(value['format'] == 'ain-intake-workload-v1' and value['data_kind'] in ('synthetic', 'historical_us_research'))
    require(receipt['disposition'] == 'accepted' and value['declared_source_url'] == receipt['declared_source_url'])
    require(all(value[key] is False for key in ('calendar_authority_verified', 'receipt_authenticated',
        'source_rights_verified', 'primary_database_accessed', 'training_performed', 'production_ready')))
    require(value['availability_basis'] == 'local_snapshot_scan_completion_not_historical_publication')
    require(value['coverage_scope'] == 'complete_selected_archive_reporting_carrier_subset_not_all_airport_operations')
    provenance = value['provenance']
    require(isinstance(provenance, dict) and set(provenance) == {'run_id', 'archive_sha256', 'receipt_sha256', 'calendar_file_sha256'})
    require(provenance['run_id'] == receipt['run_id'] and provenance['archive_sha256'] == receipt['archive_sha256'])
    require(provenance['receipt_sha256'] == hashlib.sha256(envelope['receipt_text'].encode()).hexdigest()
            and provenance['calendar_file_sha256'] == hashlib.sha256(envelope['calendar_text'].encode()).hexdigest())
    validate_calendar(calendar, receipt['declared_period'], value['data_kind'] == 'synthetic')
    imported = value['import_counts']
    require(isinstance(imported, dict) and set(imported) == {'status', 'sha256', 'source_url', 'period', 'rows_read', 'rows_inserted', 'duplicate_rows'})
    source = 'urn:ain:synthetic-bts-schema:' + receipt['declared_period'] if value['data_kind'] == 'synthetic' else receipt['declared_source_url']
    require(imported['status'] == 'imported' and imported['sha256'] == provenance['archive_sha256']
            and imported['period'] == receipt['declared_period'] and imported['source_url'] == source)
    for key, expected in [('rows_read', receipt['rows_read']), ('rows_inserted', receipt['unique_identities']), ('duplicate_rows', receipt['identical_duplicates'])]:
        require(type(imported[key]) is int and imported[key] == expected)
    observations = value['observations']; quality = value['quality']
    require(isinstance(observations, list) and isinstance(quality, list)
            and len(observations) == len(quality) == len(calendar['days']))
    daily = []; times = set()
    for row, diagnostic, window in zip(observations, quality, calendar['days']):
        validate_row(row)
        require(row['data_kind'] == value['data_kind'] and row['airport'] == calendar['airport']
                and all(row[key] == window[key] for key in window))
        require(row['source_ref'] == 'BTS_RESEARCH_INTAKE:' + receipt['run_id'])
        raw = {key: item for key, item in row.items() if key != 'source_sha256'}
        require(row['source_sha256'] == hashlib.sha256(canonical({'provenance': provenance, 'observation': raw})).hexdigest())
        require(isinstance(diagnostic, dict) and set(diagnostic) == {'service_date', 'unique_reported_records', 'completed_missing_delay', 'coverage_complete'})
        require(diagnostic['service_date'] == row['service_date'] and diagnostic['coverage_complete'] is row['coverage_complete'])
        for key in ('unique_reported_records', 'completed_missing_delay'):
            require(type(diagnostic[key]) is int and 0 <= diagnostic[key] <= receipt['unique_identities'])
        require(row['completed_departures'] + diagnostic['completed_missing_delay'] <= diagnostic['unique_reported_records']
                and row['coverage_complete'] == (diagnostic['completed_missing_delay'] == 0))
        times.add(row['available_at_utc'])
        daily.append({'service_date': row['service_date'], 'reported_records': diagnostic['unique_reported_records'],
            'observed_completed_departures': row['completed_departures'], 'delayed_departures': row['delayed_departures'],
            'completed_missing_delay': diagnostic['completed_missing_delay'], 'coverage_complete': row['coverage_complete']})
    require(len(times) == 1 and utc(next(iter(times))) >= utc(calendar['days'][-1]['window_end_utc']))
    totals = {key: sum(row[key] for row in daily) for key in ('reported_records', 'observed_completed_departures', 'delayed_departures', 'completed_missing_delay')}
    require(totals['reported_records'] <= receipt['unique_identities'])
    result = {'format': 'ain-workload-view-v1', 'data_kind': value['data_kind'], 'airport': calendar['airport'],
        'period': receipt['declared_period'], 'available_at_utc': next(iter(times)), 'daily': daily, 'totals': totals,
        'source': {**provenance, 'declared_source_url': receipt['declared_source_url']},
        'coverage_scope': value['coverage_scope'], 'availability_basis': value['availability_basis'],
        'retrospective_only': True, 'forecast_performance_evaluated': False,
        'receipt_authenticated': False, 'calendar_authority_verified': False, 'source_rights_verified': False,
        'primary_database_checked': False, 'production_ready': False}
    if role == 'admin': result['admin_evidence'] = {'receipt': receipt, 'calendar': calendar}
    return result


def load_workload(state, role):
    from pipelines.batch_lineage import read_receipt
    path = Path(state) / 'workload-dashboard/snapshot.json'
    require(not any(item.is_symlink() or getattr(item, 'is_junction', lambda: False)() for item in (path, path.parent)))
    return project(json.loads(read_receipt(path)), role)


def load_profile(state, role):
    from ml.workload_profile import analyze
    require(role in ('admin', 'researcher', 'viewer'))
    # Analysis always consumes the non-admin projection, even for an administrator.
    return analyze(load_workload(state, 'researcher'))
