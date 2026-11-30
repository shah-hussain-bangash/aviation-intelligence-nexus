"""Generate pinned research day windows from explicit airport mapping and TZif bytes."""
import argparse
import calendar
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import struct
from zoneinfo import ZoneInfo

from pipelines.batch_lineage import read_receipt
from pipelines.synthetic_ingestion import host
from pipelines.workload_intake import validate_calendar
from rag.semantic_review import canonical, new_output, require


def validate_mapping(value):
    require(isinstance(value, dict) and set(value) == {'format', 'data_kind', 'airport', 'timezone', 'source_ref', 'source_sha256'}
            and value['format'] == 'ain-airport-timezone-v1', 'Mapping fields changed')
    require(value['data_kind'] in ('synthetic', 'historical_us_research'), 'Explicit mapping scope required')
    require(isinstance(value['airport'], str) and re.fullmatch('[A-Z]{3}', value['airport']), 'Airport required')
    require(isinstance(value['timezone'], str) and len(value['timezone']) <= 100
            and re.fullmatch(r'[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)*', value['timezone']), 'Normalized timezone key required')
    require(isinstance(value['source_ref'], str) and 1 <= len(value['source_ref']) <= 200
            and isinstance(value['source_sha256'], str) and re.fullmatch('[a-f0-9]{64}', value['source_sha256']), 'Declared mapping source required')


def read_zone(raw, key):
    require(isinstance(raw, bytes) and 44 <= len(raw) <= 64000, 'Bounded TZif bytes required')
    def header(offset):
        require(raw[offset:offset + 4] == b'TZif' and raw[offset + 4:offset + 5] in (b'\0', b'2', b'3', b'4')
                and len(raw) >= offset + 44, 'TZif header required')
        gmt, standard, leaps, times, types, chars = struct.unpack('>6I', raw[offset + 20:offset + 44])
        require(leaps == 0 and 1 <= types <= 256 and times <= 4096 and chars <= 8192
                and gmt in (0, types) and standard in (0, types), 'Unsupported TZif counts or leap-second scale')
        return gmt + standard + times * 5 + types * 6 + chars
    block = header(0)
    if raw[4:5] != b'\0': header(44 + block)
    return ZoneInfo.from_file(io.BytesIO(raw), key=key)


def midnight_utc(service, zone):
    local = datetime.combine(service, datetime.min.time())
    candidates = set()
    for fold in (0, 1):
        instant = local.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        if instant.astimezone(zone).replace(tzinfo=None) == local: candidates.add(instant)
    require(len(candidates) == 1, 'Ambiguous or nonexistent local midnight requires review')
    return next(iter(candidates))


def generate(mapping, tzif, period):
    validate_mapping(mapping)
    require(isinstance(period, str) and re.fullmatch(r'\d{4}-\d{2}', period), 'ISO month required')
    year, month = map(int, period.split('-'))
    require(1900 <= year <= 2099 and 1 <= month <= 12, 'Supported calendar range is 1900 through 2099')
    zone = read_zone(tzif, mapping['timezone']); days = []
    def stamp(value): return value.strftime('%Y-%m-%dT%H:%M:%SZ')
    for offset in range(1, calendar.monthrange(year, month)[1] + 1):
        service = date(year, month, offset)
        days.append({'service_date': service.isoformat(), 'window_start_utc': stamp(midnight_utc(service, zone)),
                     'window_end_utc': stamp(midnight_utc(service + timedelta(days=1), zone))})
    evidence = {'format': 'ain-timezone-calendar-evidence-v1', 'mapping': mapping,
                'mapping_canonical_sha256': hashlib.sha256(canonical(mapping)).hexdigest(),
                'tzif_sha256': hashlib.sha256(tzif).hexdigest(), 'period': period, 'days': days,
                'mapping_authority_verified': False, 'timezone_file_authenticated': False, 'production_ready': False}
    result = {'format': 'ain-origin-calendar-v1', 'data_kind': mapping['data_kind'], 'airport': mapping['airport'],
              'period': period, 'source_ref': 'AIN_PINNED_TIMEZONE:' + mapping['timezone'],
              'source_sha256': hashlib.sha256(canonical(evidence)).hexdigest(), 'days': days}
    validate_calendar(result, period, mapping['data_kind'] == 'synthetic')
    return {'calendar': result, 'evidence': evidence}


def prepare(mapping_file, mapping_sha256, tzif_file, tzif_sha256, period, output):
    host()
    require(all(isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value)
                for value in (mapping_sha256, tzif_sha256)), 'Explicit input pins required')
    mapping_bytes = read_receipt(Path(mapping_file)); tzif_bytes = read_receipt(Path(tzif_file))
    require(hashlib.sha256(mapping_bytes).hexdigest() == mapping_sha256
            and hashlib.sha256(tzif_bytes).hexdigest() == tzif_sha256, 'Calendar input content mismatch')
    generated = generate(json.loads(mapping_bytes), tzif_bytes, period)
    target = new_output(output); target.mkdir(exist_ok=False)
    (target / 'mapping.json').write_bytes(mapping_bytes); (target / 'timezone.tzif').write_bytes(tzif_bytes)
    for name, value in [('calendar.json', generated['calendar']), ('generation.json', generated['evidence'])]:
        (target / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return {'output': str(target), 'data_kind': generated['calendar']['data_kind'], 'days': len(generated['calendar']['days']),
            'calendar_file_sha256': hashlib.sha256((target / 'calendar.json').read_bytes()).hexdigest(),
            'mapping_authority_verified': False, 'timezone_file_authenticated': False, 'production_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mapping', type=Path, required=True); parser.add_argument('--mapping-sha256', required=True)
    parser.add_argument('--tzif', type=Path, required=True); parser.add_argument('--tzif-sha256', required=True)
    parser.add_argument('--period', required=True); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.mapping, args.mapping_sha256, args.tzif, args.tzif_sha256, args.period, args.output), indent=2))


if __name__ == '__main__': main()
