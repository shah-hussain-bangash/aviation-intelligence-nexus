"""Install a verified monthly comparison into an existing research state; no deployment."""
import json
import argparse
from pathlib import Path

from pipelines.synthetic_ingestion import host
from rag.semantic_review import require
from services.api.workload_comparison import project


def install(comparison_directory, state):
    host()
    source = Path(comparison_directory)
    target = Path(state) / 'workload-dashboard/monthly-comparison.json'
    require(source.is_dir() and not source.is_symlink(), 'Comparison directory must be explicit and regular')
    require(target.parent.is_dir() and not target.parent.is_symlink(), 'Existing workload dashboard state required')
    source_views = source / 'source-views.json'; source_comparison = source / 'comparison.json'
    require(all(path.is_file() and not path.is_symlink() for path in (source_views, source_comparison)),
        'Comparison metadata files must be regular files')
    views_raw = source_views.read_bytes(); comparison_raw = source_comparison.read_bytes()
    require(len(views_raw) + len(comparison_raw) <= 512_000, 'Prepared comparison exceeds read limit')
    views = json.loads(views_raw)
    comparison = json.loads(comparison_raw)
    envelope = {'format': 'ain-workload-monthly-comparison-snapshot-v1',
        'source_views': views, 'comparison': comparison}
    projected = project(envelope, 'researcher')
    encoded = (json.dumps(envelope, ensure_ascii=True, allow_nan=False, separators=(',', ':')) + '\n').encode()
    require(len(encoded) <= 512_000, 'Comparison snapshot exceeds read limit')
    with target.open('xb') as stream:
        stream.write(encoded)
    return {'installed': True, 'airport': projected['airport'], 'periods': len(projected['months']),
        'data_kind': projected['data_kind'], 'source_views_revalidated': True,
        'raw_archive_copied': False, 'database_copied': False, 'deployment_performed': False,
        'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparison', type=Path, required=True)
    parser.add_argument('--state', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(install(args.comparison, args.state), indent=2))


if __name__ == '__main__': main()
