# db-query-plan-audit

Runs `EXPLAIN QUERY PLAN` across SQLite queries to flag full table scans, recognize index searches, and suggest missing indexes. Written in Python for storage engines, SQLite internals, and caching, it runs locally and its test suite is fully testable offline.

## Problem

Slow queries hide in plans nobody reads. This auditor flags SCAN-without-index plans as high severity and heuristically suggests indexes for WHERE/ORDER BY columns.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Audit a query:

```bash
db-query-plan-audit "SELECT * FROM items WHERE name = ?" --json
```

3. With parameters:

```bash
db-query-plan-audit "SELECT * FROM items WHERE name = ?" --params widget --json
```

## Architecture

Plan details classify as full-scan (SCAN without USING INDEX), index-search, or covering-index. Suggestions parse the FROM table plus WHERE/ORDER BY columns and diff against existing indexes.

## Usage

```python
from db_query_plan_audit import audit_query

report = audit_query(conn, "SELECT * FROM t WHERE c = ?")
print(report["findings"])
```

CLI flags: optional positional `query`, `--db PATH`, `--params ...`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
