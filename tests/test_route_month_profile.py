"""Synthetic checks for the private route-month analysis contract."""
import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path

from pipelines.route_month_profile import (
    PERIODS,
    ROOT,
    _aggregate,
    _validate_profile,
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
        "sources": sources,
        "metric": "DepDelay >= 15 minutes among non-cancelled, non-diverted rows with observed DepDelay",
        "grouping": "directional origin-destination route by reporting month; carriers combined",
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
                        ("BTS_REPORTING_CARRIER", "2025-02-01", "SFO", "SEA", 1, 0, None),
                    ],
                )
                connection.commit()
            finally:
                connection.close()
            result = _aggregate(database)
        january = result[0]
        self.assertEqual((january["unique_source_rows"], january["cancelled"], january["diverted"]), (5, 1, 1))
        self.assertEqual(january["completed_missing_departure_delay"], 1)
        self.assertEqual(january["eligible_completed_nondiverted"], 2)
        self.assertEqual(january["departure_delay_15_or_more"], 1)
        february = result[1]
        self.assertEqual(february["eligible_completed_nondiverted"], 0)
        self.assertIsNone(february["rate_and_interval"]["rate"])
        self.assertIsNone(february["rate_and_interval"]["wilson_95"])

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


if __name__ == "__main__":
    unittest.main()
