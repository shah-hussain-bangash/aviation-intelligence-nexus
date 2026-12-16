"""Synthetic checks for the private route-month analysis contract."""
import copy
from contextlib import redirect_stdout
import csv
import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path

from pipelines.intake_bts import intake
from pipelines.route_month_profile import (
    PERIODS,
    build,
    main,
    ROOT,
    _aggregate,
    _validate_profile,
    _validate_indicator_consistency,
    proportion,
)


def profile_fixture():
    sources = []
    groups = []
    for month in PERIODS:
        run_id = str(len(sources) + 1) * 32
        sources.append({
            "period": month,
            "run_id": run_id,
            "receipt_sha256": "a" * 64,
            "archive_sha256": ("b" if month.endswith("1") else "c") * 64,
            "rows_read": 1,
            "unique_identities": 1,
            "identical_duplicates": 0,
            "raw_indicator_check": True,
            "receipt_authenticated": False,
            "source_rights_verified": False,
        })
        groups.append({
            "period": month,
            "origin": "JFK",
            "destination": "LAX",
            "unique_source_rows": 1,
            "cancelled": 0,
            "diverted": 0,
            "completed_missing_departure_delay": 0,
            "eligible_completed_nondiverted": 1,
            "departure_delay_15_or_more": 1,
            "rate_and_interval": proportion(1, 1),
        })
    return {
        "format": "ain-route-month-profile-v1",
        "scope": "retrospective_us_reporting_carrier_research_only",
        "source_views_sha256": "d" * 64,
        "origin_airport": "JFK",
        "sources": sources,
        "metric": "DepDelay >= 15 minutes among non-cancelled, non-diverted rows with observed DepDelay",
        "grouping": "directional routes departing the selected origin airport by reporting month; carriers combined",
        "small_cell_policy": {
            "status": "provisional_reviewer_decision_pending",
            "suppression": "none",
            "rankings": "not produced",
            "zero_denominator": "rate and interval unavailable",
            "interval": "nominal 95% Wilson score; descriptive only",
        },
        "raw_schema_check": "DepDel15 consistency and empty unnamed-column validation on the exact hashed archives",
        "groups": groups,
        "limitations": ["research only"],
        "receipt_authenticated": False,
        "source_rights_verified": False,
        "primary_database_accessed": False,
        "model_fitted": False,
        "dashboard_connected": False,
        "production_ready": False,
    }


class RouteMonthProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        private_root = ROOT / ".local"
        is_junction = getattr(private_root, "is_junction", lambda: False)
        if private_root.is_symlink() or is_junction():
            raise RuntimeError("Refusing redirected private test directory")
        private_root.mkdir(exist_ok=True)

    def test_aggregate_counts_exclusions_and_zero_denominator(self):
        with tempfile.TemporaryDirectory(dir=ROOT / ".local") as folder:
            database = Path(folder) / "fixture.sqlite3"
            connection = sqlite3.connect(database)
            try:
                connection.execute(
                    """CREATE TABLE flights (
                        source TEXT, flight_date TEXT, origin TEXT, destination TEXT,
                        cancelled INTEGER, diverted INTEGER, departure_delay_minutes REAL
                    )"""
                )
                connection.executemany(
                    "INSERT INTO flights VALUES (?,?,?,?,?,?,?)",
                    [
                        ("BTS_REPORTING_CARRIER", "2025-01-02", "JFK", "LAX", 0, 0, 15),
                        ("BTS_REPORTING_CARRIER", "2025-01-03", "JFK", "LAX", 0, 0, 14),
                        ("BTS_REPORTING_CARRIER", "2025-01-04", "JFK", "LAX", 1, 0, 90),
                        ("BTS_REPORTING_CARRIER", "2025-01-05", "JFK", "LAX", 0, 1, 90),
                        ("BTS_REPORTING_CARRIER", "2025-01-06", "JFK", "LAX", 0, 0, None),
                        ("BTS_REPORTING_CARRIER", "2025-02-01", "JFK", "SEA", 1, 0, None),
                        ("BTS_REPORTING_CARRIER", "2025-01-07", "SFO", "SEA", 0, 0, 90),
                    ],
                )
                connection.commit()
            finally:
                connection.close()
            result = _aggregate(database, "JFK")
        self.assertEqual(len(result), 2)
        self.assertTrue(all(row["origin"] == "JFK" for row in result))
        january = result[0]
        self.assertEqual((january["unique_source_rows"], january["cancelled"], january["diverted"]), (5, 1, 1))
        self.assertEqual(january["completed_missing_departure_delay"], 1)
        self.assertEqual(january["eligible_completed_nondiverted"], 2)
        self.assertEqual(january["departure_delay_15_or_more"], 1)
        february = result[1]
        self.assertEqual(february["eligible_completed_nondiverted"], 0)
        self.assertIsNone(february["rate_and_interval"]["rate"])
        self.assertIsNone(february["rate_and_interval"]["wilson_95"])

    def test_raw_indicator_rescan_rejects_inconsistent_delay_flag(self):
        fields = ["FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline",
                  "Origin", "Dest", "CRSDepTime", "DepDelay", "ArrDelay",
                  "Cancelled", "Diverted", "DepDel15", ""]
        csv_text = io.StringIO(newline="")
        writer = csv.writer(csv_text)
        writer.writerow(fields)
        writer.writerow(["2025-01-02", "AA", "1", "JFK", "LAX", "0900",
                         "14", "", "0", "0", "1", ""])
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "inconsistent.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
                zipped.writestr("data.csv", csv_text.getvalue())
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, "DepDelay and DepDel15 disagree"):
                _validate_indicator_consistency(archive, digest, "2025-01", 1)

    def test_raw_rescan_rejects_non_calendar_date_with_matching_month_prefix(self):
        fields = ["FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline",
                  "Origin", "Dest", "CRSDepTime", "DepDelay", "ArrDelay",
                  "Cancelled", "Diverted", "DepDel15", ""]
        csv_text = io.StringIO(newline="")
        writer = csv.writer(csv_text)
        writer.writerow(fields)
        writer.writerow(["2025-02-30", "AA", "1", "JFK", "LAX", "0900",
                         "14", "", "0", "0", "0", ""])
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "invalid-date.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
                zipped.writestr("data.csv", csv_text.getvalue())
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, "Invalid BTS flight date"):
                _validate_indicator_consistency(archive, digest, "2025-02", 1)

    def test_aggregate_rejects_overlapping_cancelled_and_diverted_row(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "overlap.sqlite3"
            connection = sqlite3.connect(database)
            try:
                connection.execute(
                    """CREATE TABLE flights (
                        source TEXT, flight_date TEXT, origin TEXT, destination TEXT,
                        cancelled INTEGER, diverted INTEGER, departure_delay_minutes REAL
                    )"""
                )
                connection.execute(
                    "INSERT INTO flights VALUES (?,?,?,?,?,?,?)",
                    ("BTS_REPORTING_CARRIER", "2025-01-02", "JFK", "LAX", 1, 1, None),
                )
                connection.commit()
            finally:
                connection.close()
            with self.assertRaisesRegex(ValueError, "outcome counts do not partition source rows"):
                _aggregate(database, "JFK")

    def test_profile_rejects_non_partitioned_route_month_counts(self):
        profile = profile_fixture()
        profile["groups"][0]["cancelled"] = 1
        with self.assertRaisesRegex(ValueError, "outcome counts do not partition source rows"):
            _validate_profile(profile)

    def test_profile_accepts_reconciled_counts_and_intervals(self):
        self.assertEqual(_validate_profile(profile_fixture())["format"], "ain-route-month-profile-v1")

    def test_profile_rejects_changed_rate_and_authority_flags(self):
        changed_rate = profile_fixture()
        changed_rate["groups"][0]["rate_and_interval"]["events"] = 0
        with self.assertRaises(ValueError):
            _validate_profile(changed_rate)
        changed_authority = profile_fixture()
        changed_authority["source_rights_verified"] = True
        with self.assertRaises(ValueError):
            _validate_profile(changed_authority)

    def test_profile_rejects_duplicate_or_missing_month_groups(self):
        duplicate = profile_fixture()
        duplicate["groups"].append(copy.deepcopy(duplicate["groups"][0]))
        with self.assertRaises(ValueError):
            _validate_profile(duplicate)
        missing = profile_fixture()
        missing["groups"].pop()
        with self.assertRaises(ValueError):
            _validate_profile(missing)


    def test_synthetic_receipt_bound_cli_flow_stays_private_and_descriptive(self):
        with tempfile.TemporaryDirectory(dir=ROOT / ".local") as folder:
            private = Path(folder)
            intake_root = private / "intake"
            intake_root.mkdir()
            manifest_rows = []
            for month in PERIODS:
                year, month_number = map(int, month.split("-"))
                archive = private / f"{month}.zip"
                csv_text = io.StringIO(newline="")
                fields = ["FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline",
                          "Origin", "Dest", "CRSDepTime", "DepDelay", "ArrDelay",
                          "Cancelled", "Diverted", "DepDel15", ""]
                writer = csv.writer(csv_text)
                writer.writerow(fields)
                day = f"{month}-01"
                writer.writerows([
                    [day, "AA", "1", "JFK", "LAX", "0900", "15", "", "0", "0", "1", ""],
                    [day, "AA", "2", "JFK", "LAX", "1000", "14", "", "0", "0", "0", ""],
                    [day, "AA", "3", "JFK", "LAX", "1100", "90", "", "1", "0", "1", ""],
                    [day, "AA", "4", "JFK", "LAX", "1200", "90", "", "0", "1", "1", ""],
                ])
                with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
                    zipped.writestr("data.csv", csv_text.getvalue())
                receipt = intake(archive, intake_root, year, month_number)
                self.assertEqual(receipt["disposition"], "accepted")
                receipt_path = intake_root / "accepted" / receipt["run_id"] / "receipt.json"
                receipt_bytes = receipt_path.read_bytes()
                manifest_rows.append({
                    "format": "ain-workload-view-v1",
                    "data_kind": "historical_us_research",
                    "period": month,
                    "retrospective_only": True,
                    "production_ready": False,
                    "receipt_authenticated": False,
                    "source_rights_verified": False,
                    "airport": "JFK",
                    "source": {
                        "archive_sha256": receipt["archive_sha256"],
                        "calendar_file_sha256": "e" * 64,
                        "declared_source_url": receipt["declared_source_url"],
                        "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
                        "run_id": receipt["run_id"],
                    },
                })
            manifest = private / "source-views.json"
            manifest.write_text(json.dumps(manifest_rows), encoding="utf-8")
            bound_archive = intake_root / "accepted" / manifest_rows[0]["source"]["run_id"] / "archive.zip"
            original_archive = bound_archive.read_bytes()
            bound_archive.write_bytes(original_archive + b"changed")
            refused_output = private / "tampered-profile"
            with self.assertRaises(ValueError):
                build(manifest, intake_root / "accepted", refused_output)
            self.assertFalse(refused_output.exists())
            bound_archive.write_bytes(original_archive)
            output = private / "profile"
            stdout = io.StringIO()
            with patch("sys.argv", [
                "route-month-profile",
                "--source-views", str(manifest),
                "--intake-root", str(intake_root / "accepted"),
                "--output", str(output),
            ]), redirect_stdout(stdout):
                main()
            result = json.loads(stdout.getvalue())
            profile = json.loads((output / "route-month-profile.json").read_text(encoding="utf-8"))
            self.assertEqual({path.name for path in output.iterdir()}, {"route-month-profile.json"})
    
        self.assertTrue(result["created"])
        self.assertFalse(result["dashboard_connected"])
        self.assertFalse(result["source_rights_verified"])
        self.assertFalse(result["production_ready"])
        self.assertEqual(len(profile["groups"]), len(PERIODS))
        for group in profile["groups"]:
            self.assertEqual(group["unique_source_rows"], 4)
            self.assertEqual(group["cancelled"], 1)
            self.assertEqual(group["diverted"], 1)
            self.assertEqual(group["eligible_completed_nondiverted"], 2)
            self.assertEqual(group["departure_delay_15_or_more"], 1)
            self.assertFalse(profile["sources"][PERIODS.index(group["period"])]["source_rights_verified"])



if __name__ == "__main__":
    unittest.main()
