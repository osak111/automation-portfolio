"""Messy Document / Web Snippet -> Clean Structured JSON / CSV / SQLite ETL Pipeline.

Demonstrates the exact $150/day productized data-pipeline pattern:
1. Parse messy, inconsistent text/invoice/listing blocks with deterministic regex + fallback rules.
2. Normalize currencies, dates, emails, amounts, and deduplicate by composite key.
3. Quarantine malformed records with explicit failure reasons (never silently drop data).
4. Export validated records to JSON, CSV, and SQLite.

Zero external dependencies (Python 3.10+ stdlib only) so clients can run it anywhere.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
AMOUNT_RE = re.compile(r"(USD|EUR|GBP|RMB|CNY|\$|€|¥)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)", re.I)
DATE_RE = re.compile(r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})日?")
INVOICE_ID_RE = re.compile(r"(?:\b(?:inv(?:oice)?|id|ref)|单号)[\s\u3000:：#-]+([A-Z0-9-]*\d[A-Z0-9-]{2,19})\b", re.I)
CUR_MAP = {"$": "USD", "€": "EUR", "¥": "CNY", "RMB": "CNY"}


@dataclass(frozen=True)
class CleanRecord:
    record_id: str
    source_block: int
    ref_code: str
    issue_date: str
    currency: str
    amount: float
    contact_email: str
    summary: str
    fingerprint: str


def normalize_currency(raw: str) -> str:
    up = raw.strip().upper()
    return CUR_MAP.get(up, up)


def normalize_date(text: str) -> str | None:
    m = DATE_RE.search(text)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        return datetime(y, mo, d).strftime("%Y-%m-%d")
    except ValueError:
        return None


def parse_block(block: str, index: int) -> tuple[CleanRecord | None, dict | None]:
    raw = " ".join(block.split()).strip()
    if not raw:
        return None, {"source_block": index, "reason": "empty_block", "raw": ""}

    errors: list[str] = []
    ref_m = INVOICE_ID_RE.search(raw)
    ref_code = ref_m.group(1).upper() if ref_m else ""
    if not ref_code:
        errors.append("missing_ref_code")

    date_val = normalize_date(raw)
    if not date_val:
        errors.append("missing_or_invalid_date")

    amt_m = AMOUNT_RE.search(raw)
    if not amt_m:
        errors.append("missing_amount")
        currency, amount = "", 0.0
    else:
        currency = normalize_currency(amt_m.group(1))
        amount = float(amt_m.group(2).replace(",", ""))
        if amount <= 0:
            errors.append("non_positive_amount")

    email_m = EMAIL_RE.search(raw)
    contact_email = email_m.group(0).lower() if email_m else ""
    if not contact_email:
        errors.append("missing_email")

    if errors:
        return None, {
            "source_block": index,
            "reason": ",".join(errors),
            "raw": raw[:240],
        }

    fp_input = f"{ref_code}|{date_val}|{currency}|{amount:.2f}|{contact_email}"
    fingerprint = hashlib.sha256(fp_input.encode("utf-8")).hexdigest()[:16]
    summary = raw[:140]
    return (
        CleanRecord(
            record_id=f"rec-{fingerprint[:8]}",
            source_block=index,
            ref_code=ref_code,
            issue_date=date_val,
            currency=currency,
            amount=round(amount, 2),
            contact_email=contact_email,
            summary=summary,
            fingerprint=fingerprint,
        ),
        None,
    )


def run_pipeline(raw_text: str) -> dict:
    blocks = re.split(r"\n\s*---+\s*\n|\n{2,}", raw_text.strip())
    clean: list[CleanRecord] = []
    quarantine: list[dict] = []
    seen_fp: set[str] = set()
    duplicates = 0

    for idx, block in enumerate(blocks, start=1):
        rec, err = parse_block(block, idx)
        if err:
            quarantine.append(err)
            continue
        assert rec is not None
        if rec.fingerprint in seen_fp:
            duplicates += 1
            quarantine.append(
                {
                    "source_block": idx,
                    "reason": "duplicate_fingerprint",
                    "raw": rec.ref_code,
                }
            )
            continue
        seen_fp.add(rec.fingerprint)
        clean.append(rec)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "stats": {
            "total_blocks": len(blocks),
            "valid": len(clean),
            "quarantined": len(quarantine),
            "duplicates": duplicates,
        },
        "records": [asdict(r) for r in clean],
        "quarantine": quarantine,
    }


def export_all(result: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    # 1. JSON report (records + quarantine + stats)
    (out_dir / "clean_records.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # 2. CSV (valid records only)
    records = result["records"]
    fields = [
        "record_id",
        "source_block",
        "ref_code",
        "issue_date",
        "currency",
        "amount",
        "contact_email",
        "summary",
        "fingerprint",
    ]
    with (out_dir / "clean_records.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(records)
    # 3. SQLite database
    db_path = out_dir / "clean_records.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    try:
        con.execute(
            """CREATE TABLE records (
                record_id TEXT PRIMARY KEY,
                source_block INTEGER,
                ref_code TEXT,
                issue_date TEXT,
                currency TEXT,
                amount REAL,
                contact_email TEXT,
                summary TEXT,
                fingerprint TEXT UNIQUE
            )"""
        )
        con.execute(
            """CREATE TABLE quarantine (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_block INTEGER,
                reason TEXT,
                raw TEXT
            )"""
        )
        con.executemany(
            """INSERT OR IGNORE INTO records
               (record_id, source_block, ref_code, issue_date, currency, amount, contact_email, summary, fingerprint)
               VALUES (:record_id,:source_block,:ref_code,:issue_date,:currency,:amount,:contact_email,:summary,:fingerprint)""",
            records,
        )
        con.executemany(
            "INSERT INTO quarantine (source_block, reason, raw) VALUES (:source_block, :reason, :raw)",
            result["quarantine"],
        )
        con.commit()
    finally:
        con.close()


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    sample_in = (base / "sample_raw.txt").read_text(encoding="utf-8")
    res = run_pipeline(sample_in)
    export_all(res, base / "output")
    print(json.dumps(res["stats"], ensure_ascii=False))
