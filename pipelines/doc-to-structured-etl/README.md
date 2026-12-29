# Messy Document → Structured JSON / CSV / SQLite ETL Pipeline

Zero-dependency Python 3.10+ reference implementation for converting inconsistent invoices, emails, and web snippets into validated, deduplicated structured datasets.

## What It Solves
- Parses multi-format dates (`YYYY-MM-DD`, `YYYY/MM/DD`, `YYYY年MM月DD日`), currencies (`$`, `€`, `¥`, `USD`, `RMB`, `CNY`, `EUR`), invoice/reference IDs, and contact emails.
- Deduplicates repeat records via SHA-256 composite fingerprint (`ref_code | date | currency | amount | email`).
- **Quarantines** malformed rows with explicit failure reasons (`missing_ref_code`, `missing_or_invalid_date`, `missing_email`, `duplicate_fingerprint`) instead of silently dropping records.
- Exports simultaneously to **JSON**, **CSV**, and **SQLite** (separate `records` and `quarantine` tables).

## Run & Test

```bash
python pipeline.py          # reads sample_raw.txt -> writes output/clean_records.{json,csv,db}
python -m unittest -v       # verifies extraction, dedup, quarantine, and all 3 exports
```

## Extendability
- Plug OCR/PDF extraction (`pypdf` / Vision LLM) upstream or wrap `run_pipeline()` inside a **FastAPI** endpoint triggered by **n8n** webhooks.
