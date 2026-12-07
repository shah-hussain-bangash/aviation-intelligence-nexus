"""Emit a compact, report-only severity summary for Trivy JSON reports.

The archived JSON remains the detailed evidence. This summary does not set a
threshold, suppress findings, or determine exploitability.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import os
import sys

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")


def summarize(path: Path) -> tuple[Counter[str], int, int, list[tuple[str, str, str, str, str, str]]]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(report, dict) or not isinstance(report.get("Results"), list):
        raise ValueError("Trivy report must contain a Results array")
    counts: Counter[str] = Counter({severity: 0 for severity in SEVERITIES})
    findings = 0
    identifiers: set[str] = set()
    high_critical: set[tuple[str, str, str, str, str, str]] = set()
    for result in report["Results"]:
        if not isinstance(result, dict):
            raise ValueError("Each Trivy result must be an object")
        vulnerabilities = result.get("Vulnerabilities") or []
        if not isinstance(vulnerabilities, list):
            raise ValueError("Vulnerabilities must be an array")
        for item in vulnerabilities:
            if not isinstance(item, dict):
                raise ValueError("Each vulnerability finding must be an object")
            severity = item.get("Severity")
            if not isinstance(severity, str) or severity.upper() not in counts:
                severity = "UNKNOWN"
            severity = severity.upper()
            counts[severity] += 1
            findings += 1
            identifier = item.get("VulnerabilityID")
            if isinstance(identifier, str) and identifier.strip():
                identifier = identifier.strip()
                identifiers.add(identifier)
            else:
                identifier = "unidentified"
            if severity in ("CRITICAL", "HIGH"):
                high_critical.add((severity, identifier, str(item.get("PkgName") or "unknown"),
                    str(item.get("InstalledVersion") or "unknown"), str(item.get("PkgPath") or "not stated"),
                    str(item.get("FixedVersion") or "not stated")))
    ordered = sorted(high_critical, key=lambda row: (0 if row[0] == "CRITICAL" else 1, *row[1:]))
    return counts, findings, len(identifiers), ordered


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def render(image: str, counts: Counter[str], findings: int, unique_ids: int,
           high_critical: list[tuple[str, str, str, str, str, str]]) -> str:
    rows = "\n".join(f"| {severity.title()} | {counts[severity]} |" for severity in SEVERITIES)
    detail_rows = "\n".join(
        "| " + " | ".join(markdown_cell(value) for value in item) + " |" for item in high_critical
    ) or "| — | — | — | — | — | — |"
    return (
        f"### Trivy report summary — {image}\n\n"
        f"Reported finding occurrences: **{findings}**; distinct vulnerability IDs: **{unique_ids}**.\n\n"
        "| Severity | Findings |\n| --- | ---: |\n"
        f"{rows}\n\n"
        "#### Critical and High package findings\n\n"
        "| Severity | ID | Package | Installed | Package path | Fixed version |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        f"{detail_rows}\n\n"
        "Report-only summary. These are scanner findings, not exploitability or release decisions; "
        "use the retained JSON artifact for full triage.\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--image", required=True, choices=("API", "web"))
    args = parser.parse_args()
    counts, findings, unique_ids, high_critical = summarize(args.report)
    summary = render(args.image, counts, findings, unique_ids, high_critical)
    destination = os.environ.get("GITHUB_STEP_SUMMARY")
    if destination:
        with open(destination, "a", encoding="utf-8") as output:
            output.write(summary + "\n")
    sys.stdout.write(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
