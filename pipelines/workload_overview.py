"""Export retained workload metadata to a new private research API state; no deployment."""
import argparse
import hashlib
import json
from pathlib import Path

from pipelines.batch_lineage import read_receipt
from pipelines.synthetic_ingestion import host
from rag.semantic_review import new_output, require
from services.api.workload import project


def export(prepared, workload_sha256, state):
    host(); prepared = Path(prepared)
    raw = read_receipt(prepared / 'workload.json')
    require(hashlib.sha256(raw).hexdigest() == workload_sha256, 'Prepared workload content mismatch')
    envelope = {'format': 'ain-workload-snapshot-v1', 'workload_text': raw.decode('utf-8'),
        'receipt_text': read_receipt(prepared / 'receipt.json').decode('utf-8'),
        'calendar_text': read_receipt(prepared / 'calendar.json').decode('utf-8')}
    result = project(envelope, 'admin')
    encoded = json.dumps(envelope, ensure_ascii=True, allow_nan=False).encode()
    require(len(encoded) <= 64000, 'Snapshot exceeds read limit')
    target = new_output(state); target.mkdir(exist_ok=False)
    folder = target / 'workload-dashboard'; folder.mkdir()
    with (folder / 'snapshot.json').open('xb') as stream: stream.write(encoded)
    return {'exported': True, 'data_kind': result['data_kind'], 'airport': result['airport'], 'period': result['period'],
        'daily_observations': len(result['daily']), 'primary_database_accessed': False, 'deployment_performed': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True); parser.add_argument('--workload-sha256', required=True)
    parser.add_argument('--state', type=Path, required=True); args = parser.parse_args()
    print(json.dumps(export(args.prepared, args.workload_sha256, args.state), indent=2))


if __name__ == '__main__': main()
