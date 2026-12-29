"""Unit tests for doc-to-structured-etl pipeline (stdlib unittest)."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from pipeline import export_all, run_pipeline


class TestPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(__file__).resolve().parent
        self.raw = (self.base / "sample_raw.txt").read_text(encoding="utf-8")

    def test_extract_dedup_and_quarantine(self) -> None:
        res = run_pipeline(self.raw)
        self.assertEqual(res["stats"]["total_blocks"], 6)
        self.assertEqual(res["stats"]["valid"], 3)
        self.assertEqual(res["stats"]["duplicates"], 1)
        self.assertEqual(res["stats"]["quarantined"], 3)

        currencies = {r["ref_code"]: (r["currency"], r["amount"], r["issue_date"]) for r in res["records"]}
        self.assertEqual(currencies["INV-2026-001"], ("USD", 1250.5, "2026-12-18"))
        self.assertEqual(currencies["ACN-8842"], ("CNY", 8800.0, "2026-12-20"))
        self.assertEqual(currencies["EU-7712-A"], ("EUR", 640.0, "2026-12-22"))

        reasons = [q["reason"] for q in res["quarantine"]]
        self.assertIn("duplicate_fingerprint", reasons)
        self.assertTrue(any("missing_ref_code" in r and "missing_email" in r for r in reasons))
        self.assertTrue(any("missing_or_invalid_date" in r for r in reasons))

    def test_export_json_csv_sqlite(self) -> None:
        res = run_pipeline(self.raw)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            export_all(res, out)
            loaded = json.loads((out / "clean_records.json").read_text(encoding="utf-8"))
            self.assertEqual(len(loaded["records"]), 3)
            csv_lines = (out / "clean_records.csv").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(csv_lines), 4)  # header + 3 rows
            con = sqlite3.connect(out / "clean_records.db")
            try:
                self.assertEqual(con.execute("SELECT COUNT(*) FROM records").fetchone()[0], 3)
                self.assertEqual(con.execute("SELECT COUNT(*) FROM quarantine").fetchone()[0], 3)
            finally:
                con.close()


if __name__ == "__main__":
    unittest.main()
