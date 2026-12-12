"""Build a private, receipt-bound route-month descriptive profile from retained BTS archives.

The command never reads the application database or emits raw flight rows. Its JSON
output is written only under .local and is not approved for public release.
"""
import argparse
import csv
from datetime import date
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
import time
import zipfile

from pipelines.batch_lineage import read_receipt
from pipelines.import_bts import (BoundedLines, MAX_CSV, MAX_ROWS, REQUIRED, SECONDS, SOURCE,
                                  bounded_zip_metadata, budget, import_archive, owned_snapshot)
from pipelines.verify_intake import verify_run
from rag.semantic_review import new_output, require, write_new
from services.api.route_history import proportion

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
PERIODS = tuple(f"2025-{month:02d}" for month in range(1, 6))
MAX_SOURCE_VIEWS_BYTES = 2_000_000
RUN_ID = re.compile(r"[a-f0-9]{32}")
SHA256 = re.compile(r"[a-f0-9]{64}")


def _private_path(value, label):
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    require(".." not in path.parts, f"{label} parent traversal refused")
    path = Path(os.path.abspath(path))
    local = Path(os.path.abspath(LOCAL))
    local_is_junction = getattr(local, "is_junction", lambda: False)
    require(not local.is_symlink() and not local_is_junction(), "Private .local root redirected")
    require(path != local and path.is_relative_to(local), f"{label} must stay under private .local")
    cursor = path
    while cursor != local:
        if cursor.exists() or cursor.is_symlink():
            is_junction = getattr(cursor, "is_junction", lambda: False)
            require(not cursor.is_symlink() and not is_junction(), f"{label} redirected path refused")
        cursor = cursor.parent
    return path


def _stable_bytes(path, limit):
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_size <= limit, "Input file is not a bounded regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        after_open = os.fstat(stream.fileno())
    after_path = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns)
    require(len(raw) == before.st_size and len(raw) <= limit
            and identity(before) == identity(opened) == identity(after_open) == identity(after_path),
            "Input file changed while it was read")
    return raw


def _source_views(path):
    raw = _stable_bytes(path, MAX_SOURCE_VIEWS_BYTES)
    value = json.loads(raw.decode("utf-8"))
    require(isinstance(value, list) and len(value) == len(PERIODS), "Exactly five monthly source views are required")
    require([item.get("period") for item in value if isinstance(item, dict)] == list(PERIODS),
            "Source views must cover January through May 2025 in order")
    airports = set()
    references = []
    seen_runs = set()
    seen_archives = set()
    for view, period in zip(value, PERIODS):
        require(isinstance(view, dict)
                and view.get("format") == "ain-workload-view-v1"
                and view.get("data_kind") == "historical_us_research"
                and view.get("period") == period
                and view.get("retrospective_only") is True
                and view.get("production_ready") is False
                and view.get("receipt_authenticated") is False
                and view.get("source_rights_verified") is False,
                "Source view scope or trust flags changed")
        airport = view.get("airport")
        require(isinstance(airport, str) and re.fullmatch("[A-Z]{3}", airport), "Invalid source-view airport")
        airports.add(airport)
        source = view.get("source")
        expected = {"archive_sha256", "calendar_file_sha256", "declared_source_url", "receipt_sha256", "run_id"}
        require(isinstance(source, dict) and set(source) == expected, "Source-view provenance fields changed")
        run_id = source["run_id"]
        archive_sha256 = source["archive_sha256"]
        receipt_sha256 = source["receipt_sha256"]
        require(isinstance(run_id, str) and RUN_ID.fullmatch(run_id), "Invalid intake run reference")
        require(isinstance(archive_sha256, str) and SHA256.fullmatch(archive_sha256), "Invalid archive identity")
        require(isinstance(receipt_sha256, str) and SHA256.fullmatch(receipt_sha256), "Invalid receipt identity")
        require(run_id not in seen_runs and archive_sha256 not in seen_archives, "Duplicate source references")
        seen_runs.add(run_id)
        seen_archives.add(archive_sha256)
        references.append({"period": period, **source})
    require(len(airports) == 1, "Monthly source views must use one airport scope")
    return raw, hashlib.sha256(raw).hexdigest(), next(iter(airports)), references



def _validate_indicator_consistency(archive, expected_sha256, period, expected_rows):
    deadline = time.monotonic() + SECONDS
    with owned_snapshot(archive, deadline) as (snapshot, digest):
        require(digest == expected_sha256, "Archive does not match its bound receipt")
        bounded_zip_metadata(snapshot)
        with zipfile.ZipFile(snapshot) as zipped:
            members = [entry for entry in zipped.infolist() if entry.filename.lower().endswith(".csv")]
            require(len(members) == 1 and members[0].file_size <= MAX_CSV, "Expected one bounded CSV")
            with zipped.open(members[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as text:
                reader = csv.DictReader(BoundedLines(text, deadline))
                fields = reader.fieldnames or []
                require(REQUIRED.issubset(fields) and "DepDel15" in fields
                        and len(fields) == len(set(fields)), "BTS source fields changed")
                rows = eligible = missing_delay = mismatches = 0
                for row in reader:
                    budget(deadline)
                    rows += 1
                    require(rows <= MAX_ROWS and None not in row
                            and all(value is not None for value in row.values()), "Malformed CSV row")
                    require((row.get("") or "").strip() == "", "Non-empty value under unnamed CSV column")
                    try:
                        flight_date = date.fromisoformat(row["FlightDate"]).isoformat()
                    except (TypeError, ValueError) as error:
                        raise ValueError("Invalid BTS flight date") from error
                    require(flight_date == row["FlightDate"]
                            and flight_date.startswith(period + "-"),
                            "Flight date is non-canonical or outside declared month")
                    cancelled = float(row["Cancelled"])
                    diverted = float(row["Diverted"])
                    require(cancelled in (0.0, 1.0) and diverted in (0.0, 1.0), "Invalid cancellation/diversion flag")
                    if cancelled == 0 and diverted == 0:
                        raw_delay = row["DepDelay"].strip()
                        if not raw_delay:
                            missing_delay += 1
                            continue
                        delay = float(raw_delay)
                        flag = float(row["DepDel15"])
                        require(math.isfinite(delay) and flag in (0.0, 1.0), "Invalid delay value or DepDel15 flag")
                        eligible += 1
                        if bool(flag) != (delay >= 15):
                            mismatches += 1
                require(rows == expected_rows and rows > 0, "CSV rows differ from the bound receipt")
                require(mismatches == 0, "DepDelay and DepDel15 disagree")
                return {"rows_read": rows, "eligible_with_observed_delay": eligible,
                        "completed_missing_delay": missing_delay, "depdel15_consistent": True}


def _verify_inputs(references, intake_root):
    verified = []
    for reference in references:
        run = _private_path(intake_root / reference["run_id"], "Intake run")
        require(run.is_dir() and run.name == reference["run_id"], "Selected intake run is unavailable")
        receipt_bytes = read_receipt(run / "receipt.json")
        require(hashlib.sha256(receipt_bytes).hexdigest() == reference["receipt_sha256"],
                "Receipt bytes do not match the bound source view")
        receipt = json.loads(receipt_bytes.decode("utf-8"))
        check = verify_run(run)
        require(check["verified"] is True
                and check["run_id"] == reference["run_id"]
                and check["disposition"] == "accepted"
                and check["declared_period"] == reference["period"]
                and check["archive_sha256"] == reference["archive_sha256"]
                and receipt["declared_source_url"] == reference["declared_source_url"]
                and receipt["rows_read"] == check["declared_rows_read"],
                "Receipt and archive identity check failed")
        require(read_receipt(run / "receipt.json") == receipt_bytes, "Receipt changed during verification")
        verified.append({"run": run, "receipt": receipt, "receipt_bytes": receipt_bytes, "check": check})
    return verified


def _aggregate(database, origin_airport):
    rows = []
    connection = sqlite3.connect(database)
    try:
        connection.execute("PRAGMA query_only=ON")
        connection.execute("BEGIN")
        records = connection.execute(
            """
            SELECT substr(flight_date, 1, 7) AS period, origin, destination,
                   COUNT(*) AS unique_source_rows,
                   SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END) AS cancelled,
                   SUM(CASE WHEN diverted = 1 THEN 1 ELSE 0 END) AS diverted,
                   SUM(CASE WHEN cancelled = 0 AND diverted = 0
                                  AND departure_delay_minutes IS NULL THEN 1 ELSE 0 END) AS missing_delay,
                   SUM(CASE WHEN cancelled = 0 AND diverted = 0
                                  AND departure_delay_minutes IS NOT NULL THEN 1 ELSE 0 END) AS eligible,
                   SUM(CASE WHEN cancelled = 0 AND diverted = 0
                                  AND departure_delay_minutes >= 15 THEN 1 ELSE 0 END) AS delayed_15
            FROM flights
            WHERE source = ? AND origin = ?
            GROUP BY period, origin, destination
            ORDER BY period, origin, destination
            """,
            (SOURCE, origin_airport),
        ).fetchall()
    finally:
        connection.close()
    for period, origin, destination, source_rows, cancelled, diverted, missing, eligible, delayed in records:
        values = [int(value or 0) for value in
                  (source_rows, cancelled, diverted, missing, eligible, delayed)]
        source_rows, cancelled, diverted, missing, eligible, delayed = values
        require(period in PERIODS and re.fullmatch("[A-Z]{3}", origin)
                and re.fullmatch("[A-Z]{3}", destination) and origin != destination,
                "Imported route-month identity is invalid")
        require(cancelled <= source_rows and diverted <= source_rows
                and missing + eligible <= source_rows and delayed <= eligible,
                "Route-month count invariant failed")
        rows.append({
            "period": period,
            "origin": origin,
            "destination": destination,
            "unique_source_rows": source_rows,
            "cancelled": cancelled,
            "diverted": diverted,
            "completed_missing_departure_delay": missing,
            "eligible_completed_nondiverted": eligible,
            "departure_delay_15_or_more": delayed,
            "rate_and_interval": proportion(delayed, eligible),
        })
    require(rows, "No route-month groups were produced")
    return rows



def _validate_profile(profile):
    required = {
        "format", "scope", "source_views_sha256", "origin_airport", "sources", "metric", "grouping",
        "small_cell_policy", "raw_schema_check", "groups", "limitations",
        "receipt_authenticated", "source_rights_verified", "primary_database_accessed",
        "model_fitted", "dashboard_connected", "production_ready",
    }
    require(isinstance(profile, dict) and set(profile) == required
            and profile["format"] == "ain-route-month-profile-v1"
            and profile["scope"] == "retrospective_us_reporting_carrier_research_only",
            "Profile schema or scope changed")
    require(isinstance(profile["source_views_sha256"], str)
            and SHA256.fullmatch(profile["source_views_sha256"]), "Invalid source-view identity")
    require(isinstance(profile["origin_airport"], str)
            and re.fullmatch("[A-Z]{3}", profile["origin_airport"]), "Invalid origin-airport scope")
    require(profile["receipt_authenticated"] is False
            and profile["source_rights_verified"] is False
            and profile["primary_database_accessed"] is False
            and profile["model_fitted"] is False
            and profile["dashboard_connected"] is False
            and profile["production_ready"] is False, "Profile trust boundary changed")
    expected_policy = {
        "status": "provisional_reviewer_decision_pending",
        "suppression": "none",
        "rankings": "not produced",
        "zero_denominator": "rate and interval unavailable",
        "interval": "nominal 95% Wilson score; descriptive only",
    }
    require(profile["small_cell_policy"] == expected_policy, "Display policy changed")
    require(isinstance(profile["sources"], list) and len(profile["sources"]) == len(PERIODS),
            "Profile source list changed")
    for period, source in zip(PERIODS, profile["sources"]):
        require(isinstance(source, dict)
                and set(source) == {"period", "run_id", "receipt_sha256", "archive_sha256",
                                    "rows_read", "unique_identities", "identical_duplicates",
                                    "raw_indicator_check", "receipt_authenticated", "source_rights_verified"}
                and source["period"] == period
                and isinstance(source["run_id"], str) and RUN_ID.fullmatch(source["run_id"])
                and isinstance(source["receipt_sha256"], str) and SHA256.fullmatch(source["receipt_sha256"])
                and isinstance(source["archive_sha256"], str) and SHA256.fullmatch(source["archive_sha256"])
                and source["receipt_authenticated"] is False
                and source["source_rights_verified"] is False
                and source["raw_indicator_check"] is True,
                "Profile source provenance changed")
        for key in ("rows_read", "unique_identities", "identical_duplicates"):
            require(type(source[key]) is int and source[key] >= 0, "Invalid source counts")
        require(source["rows_read"] == source["unique_identities"] + source["identical_duplicates"],
                "Source counts do not reconcile")
    require(isinstance(profile["groups"], list) and profile["groups"], "Profile has no route-month groups")
    group_keys = []
    counts = ("unique_source_rows", "cancelled", "diverted", "completed_missing_departure_delay",
              "eligible_completed_nondiverted", "departure_delay_15_or_more")
    group_fields = {"period", "origin", "destination", *counts, "rate_and_interval"}
    for group in profile["groups"]:
        require(isinstance(group, dict) and set(group) == group_fields
                and group["period"] in PERIODS
                and isinstance(group["origin"], str) and re.fullmatch("[A-Z]{3}", group["origin"])
                and group["origin"] == profile["origin_airport"]
                and isinstance(group["destination"], str) and re.fullmatch("[A-Z]{3}", group["destination"])
                and group["origin"] != group["destination"], "Invalid route-month group")
        for key in counts:
            require(type(group[key]) is int and group[key] >= 0, "Invalid route-month count")
        require(group["cancelled"] <= group["unique_source_rows"]
                and group["diverted"] <= group["unique_source_rows"]
                and group["completed_missing_departure_delay"] + group["eligible_completed_nondiverted"]
                    <= group["unique_source_rows"]
                and group["departure_delay_15_or_more"] <= group["eligible_completed_nondiverted"],
                "Route-month counts do not reconcile")
        expected = proportion(group["departure_delay_15_or_more"], group["eligible_completed_nondiverted"])
        require(group["rate_and_interval"] == expected, "Route-month rate or interval does not match counts")
        group_keys.append((group["period"], group["origin"], group["destination"]))
    require(group_keys == sorted(set(group_keys)), "Route-month groups are duplicated or unsorted")
    require(set(key[0] for key in group_keys) == set(PERIODS), "A reporting month has no groups")
    return profile


def build(source_views, intake_root, output):
    source_views = _private_path(source_views, "Source-view manifest")
    intake_root = _private_path(intake_root, "Intake root")
    require(source_views.is_file() and intake_root.is_dir(), "Source manifest or intake root unavailable")
    source_views_bytes, manifest_sha256, origin_airport, references = _source_views(source_views)
    verified = _verify_inputs(references, intake_root)
    target = Path(output)
    target = new_output(target if target.is_absolute() else ROOT / target)
    with tempfile.TemporaryDirectory(prefix="ain-route-month-", dir=LOCAL) as temporary:
        database = Path(temporary) / "research.sqlite3"
        source_records = []
        for item in verified:
            receipt = item["receipt"]
            indicator_check = _validate_indicator_consistency(
                item["run"] / "archive.zip", receipt["archive_sha256"],
                receipt["declared_period"], receipt["rows_read"])
            imported = import_archive(
                item["run"] / "archive.zip",
                database,
                int(receipt["declared_period"][:4]),
                int(receipt["declared_period"][5:7]),
                synthetic=False,
                expected_sha256=receipt["archive_sha256"],
            )
            require(imported["rows_read"] == receipt["rows_read"]
                    and imported["rows_inserted"] == receipt["unique_identities"]
                    and imported["duplicate_rows"] == receipt["identical_duplicates"],
                    "Re-scan and intake receipt counts differ")
            require(read_receipt(item["run"] / "receipt.json") == item["receipt_bytes"],
                    "Receipt changed during route-month calculation")
            after_import = verify_run(item["run"])
            require(after_import["archive_sha256"] == receipt["archive_sha256"]
                    and after_import["run_id"] == receipt["run_id"],
                    "Archive changed during route-month calculation")
            source_records.append({
                "period": receipt["declared_period"],
                "run_id": receipt["run_id"],
                "receipt_sha256": hashlib.sha256(item["receipt_bytes"]).hexdigest(),
                "archive_sha256": imported["sha256"],
                "rows_read": imported["rows_read"],
                "unique_identities": imported["rows_inserted"],
                "identical_duplicates": imported["duplicate_rows"],
                "raw_indicator_check": indicator_check["depdel15_consistent"],
                "receipt_authenticated": False,
                "source_rights_verified": False,
            })
        groups = _aggregate(database, origin_airport)
    require(_stable_bytes(source_views, MAX_SOURCE_VIEWS_BYTES) == source_views_bytes,
            "Source-view manifest changed during route-month calculation")
    profile = {
        "format": "ain-route-month-profile-v1",
        "scope": "retrospective_us_reporting_carrier_research_only",
        "source_views_sha256": manifest_sha256,
        "origin_airport": origin_airport,
        "sources": source_records,
        "metric": "DepDelay >= 15 minutes among non-cancelled, non-diverted rows with observed DepDelay",
        "raw_schema_check": "DepDel15 consistency and empty unnamed-column validation on the exact hashed archives",
        "grouping": "directional routes departing the selected origin airport by reporting month; carriers combined",
        "small_cell_policy": {
            "status": "provisional_reviewer_decision_pending",
            "suppression": "none",
            "rankings": "not produced",
            "zero_denominator": "rate and interval unavailable",
            "interval": "nominal 95% Wilson score; descriptive only",
        },
        "groups": groups,
        "limitations": [
            "Routes are filtered to the selected origin airport in the source-view manifest.",
            "Historical US reporting-carrier subset; not a global or UAE airline feed.",
            "Monthly archives are retrospective and do not establish decision-time feature availability.",
            "Intervals use an independent-binomial approximation and are not a test of route or month differences.",
            "No causal, predictive, operational, or airline-approval claim is made.",
        ],
        "receipt_authenticated": False,
        "source_rights_verified": False,
        "primary_database_accessed": False,
        "model_fitted": False,
        "dashboard_connected": False,
        "production_ready": False,
    }
    _validate_profile(profile)
    target.mkdir(exist_ok=False)
    write_new(target / "route-month-profile.json", profile)
    return {"created": True, "report": "route-month-profile.json",
            "route_month_groups": len(groups), "dashboard_connected": False,
            "source_rights_verified": False, "production_ready": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-views", type=Path, required=True)
    parser.add_argument("--intake-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args.source_views, args.intake_root, args.output)
    except Exception:
        print(json.dumps({"created": False, "error": "route_month_profile_unavailable",
                          "production_ready": False}))
        raise SystemExit(2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
