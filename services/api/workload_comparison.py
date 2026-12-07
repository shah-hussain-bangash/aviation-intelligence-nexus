"""Role-safe reader for a fixed, metadata-only monthly workload comparison."""
import json
from pathlib import Path

from services.api.intake_overview import require


def project(envelope, role):
    from ml.workload_comparison import compare
    require(role in ('admin', 'researcher', 'viewer'))
    require(isinstance(envelope, dict) and set(envelope) == {'format', 'source_views', 'comparison'})
    require(envelope['format'] == 'ain-workload-monthly-comparison-snapshot-v1')
    views = envelope['source_views']; comparison = envelope['comparison']
    require(isinstance(views, list) and 2 <= len(views) <= 12)
    # Revalidate every non-admin view and derive the returned comparison again at read time.
    from ml.workload_profile import analyze
    view_keys = {'format', 'data_kind', 'airport', 'period', 'available_at_utc', 'daily', 'totals', 'source',
        'coverage_scope', 'availability_basis', 'retrospective_only', 'forecast_performance_evaluated',
        'receipt_authenticated', 'calendar_authority_verified', 'source_rights_verified', 'primary_database_checked',
        'production_ready'}
    for view in views:
        require(isinstance(view, dict) and set(view) == view_keys)
        analyze(view)
    expected = compare(views, comparison.get('reference_period') if isinstance(comparison, dict) else None)
    require(comparison == expected)
    return expected


def load_comparison(state, role):
    path = Path(state) / 'workload-dashboard/monthly-comparison.json'
    require(not any(item.is_symlink() or getattr(item, 'is_junction', lambda: False)()
                    for item in (path, path.parent)))
    raw = path.read_bytes()
    require(len(raw) <= 512_000)
    return project(json.loads(raw), role)
