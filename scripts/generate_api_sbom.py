"""Emit an SPDX 2.3 JSON inventory of the pinned API Python lockfile.

This describes declared lockfile packages only. It does not inspect an image,
installed environment, OS packages, JavaScript runtime, or vulnerability data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOCKFILE = ROOT / "services" / "api" / "requirements-lock.txt"
LOCK_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def load_lock(path: Path = LOCKFILE) -> tuple[bytes, list[tuple[str, str]]]:
    raw = path.read_bytes()
    packages: dict[str, str] = {}
    for number, source_line in enumerate(raw.decode("utf-8").splitlines(), start=1):
        line = source_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9][A-Za-z0-9.+!_-]*)", line)
        if not match:
            raise ValueError(f"Unsupported lock entry on line {number}; expected name==version")
        name, version = match.groups()
        normalized = re.sub(r"[-_.]+", "-", name).lower()
        if normalized in packages:
            raise ValueError(f"Duplicate normalized package name on line {number}: {name}")
        packages[normalized] = version
    if not packages:
        raise ValueError("The API lockfile contains no pinned packages")
    return raw, sorted(packages.items())


def make_document(raw: bytes, packages: list[tuple[str, str]]) -> dict[str, object]:
    lock_hash = hashlib.sha256(raw).hexdigest()
    namespace_id = uuid.uuid5(uuid.NAMESPACE_URL, f"ain:api-python-lock:{lock_hash}")
    document_namespace = f"https://spdx.org/spdxdocs/ain-api-python-lock-{namespace_id}"
    lock_package_id = "SPDXRef-API-Python-Lockfile"
    spdx_packages = []
    for normalized, version in packages:
        safe = re.sub(r"[^A-Za-z0-9.-]", "-", normalized)
        package_hash = hashlib.sha256(f"{normalized}=={version}".encode()).hexdigest()[:16]
        spdx_packages.append({
            "name": normalized,
            "SPDXID": f"SPDXRef-Package-{safe}-{package_hash}",
            "versionInfo": version,
            "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False,
            "licenseConcluded": "NOASSERTION",
            "licenseDeclared": "NOASSERTION",
            "copyrightText": "NOASSERTION",
            "primaryPackagePurpose": "LIBRARY",
            "externalRefs": [{
                "referenceCategory": "PACKAGE-MANAGER",
                "referenceType": "purl",
                "referenceLocator": f"pkg:pypi/{normalized}@{version}",
            }],
            "comment": "Version pin declared by services/api/requirements-lock.txt; installed contents and dependency edges were not inspected.",
        })

    return {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": "Aviation Intelligence Nexus API Python lock inventory",
        "documentNamespace": document_namespace,
        "creationInfo": {
            "creators": ["Tool: AIN-API-Lockfile-SBOM-1.0"],
            "created": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        },
        "packages": [{
            "name": "Aviation Intelligence Nexus API Python dependency lockfile",
            "SPDXID": lock_package_id,
            "versionInfo": f"sha256-{lock_hash}",
            "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False,
            "licenseConcluded": "NOASSERTION",
            "licenseDeclared": "NOASSERTION",
            "copyrightText": "NOASSERTION",
            "primaryPackagePurpose": "APPLICATION",
            "comment": "Inventory scope is the declared package pins in services/api/requirements-lock.txt.",
        }, *spdx_packages],
        "relationships": [{
            "spdxElementId": "SPDXRef-DOCUMENT",
            "relationshipType": "DESCRIBES",
            "relatedSpdxElement": lock_package_id,
        }, *[{
            "spdxElementId": lock_package_id,
            "relationshipType": "CONTAINS",
            "relatedSpdxElement": package["SPDXID"],
        } for package in spdx_packages]],
        "annotations": [{
            "annotationDate": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "annotationType": "OTHER",
            "annotator": "Tool: AIN-API-Lockfile-SBOM-1.0",
            "comment": f"Source: services/api/requirements-lock.txt; SHA-256: {lock_hash}. This inventory does not establish license compliance, installed contents, transitive dependency edges, vulnerabilities, or production readiness.",
        }],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write SPDX JSON to this path; defaults to stdout")
    args = parser.parse_args()
    try:
        raw, packages = load_lock()
        document = make_document(raw, packages)
        serialized = json.dumps(document, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(serialized, encoding="utf-8", newline="\n")
        else:
            sys.stdout.write(serialized)
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"SBOM generation refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
