"""EXPLAIN QUERY PLAN audit flagging full scans and missing indexes."""

from __future__ import annotations

import re

_SCAN_RE = re.compile(r"\bSCAN\b")
_SEARCH_RE = re.compile(r"\bSEARCH\b")
_USING_INDEX = "USING INDEX"
_USING_COVERING = "USING COVERING INDEX"


def audit_query(conn, sql, params=()):
    rows = conn.execute(f"EXPLAIN QUERY PLAN {sql}", params).fetchall()
    details = [str(row[-1]) for row in rows]
    findings = []
    for detail in details:
        upper = detail.upper()
        if _SCAN_RE.search(upper) and _USING_INDEX not in upper:
            findings.append({"type": "full-scan", "detail": detail, "severity": "high"})
        elif _SEARCH_RE.search(upper):
            findings.append({"type": "index-search", "detail": detail, "severity": "info"})
        if _USING_COVERING in upper:
            findings.append({"type": "covering-index", "detail": detail, "severity": "info"})
    return {
        "sql": sql,
        "plan": details,
        "findings": findings,
        "has_full_scan": any(f["type"] == "full-scan" for f in findings),
    }


def suggest_indexes(conn, sql):
    """Heuristic suggestions from WHERE/ORDER BY columns lacking indexes."""
    match = re.search(r"\bFROM\s+([A-Za-z_][\w]*)", sql, re.I)
    if not match:
        return []
    table = match.group(1)
    existing = set()
    safe_table = str(table).replace('"', '""')
    for row in conn.execute(f'PRAGMA index_list("{safe_table}")'):
        safe_idx = str(row[1]).replace('"', '""')
        for info in conn.execute(f'PRAGMA index_info("{safe_idx}")'):
            existing.add(info[2])
    where_match = re.search(r"\bWHERE\b(.+?)(?:\bORDER BY\b|\bGROUP BY\b|$)", sql, re.I | re.S)
    candidates = []
    if where_match:
        segment = where_match.group(1)
        for col in re.findall(r"([A-Za-z_][\w]*)\s*(?:=|>=|<=|>|<|LIKE|IN\b)", segment, re.I):
            if col.lower() not in {"and", "or"} and col not in existing and col not in candidates:
                candidates.append(col)
    order_match = re.search(r"\bORDER BY\s+([A-Za-z_][\w]*)", sql, re.I)
    if (
        order_match
        and order_match.group(1) not in existing
        and order_match.group(1) not in candidates
    ):
        candidates.append(order_match.group(1))
    return [f'CREATE INDEX idx_{table}_{col} ON "{table}" ("{col}");' for col in candidates]


def audit_database(conn, queries):
    results = [audit_query(conn, q) for q in queries or []]
    return {
        "queries": results,
        "full_scan_count": sum(1 for r in results if r["has_full_scan"]),
        "suggestions": [s for q in queries or [] for s in suggest_indexes(conn, q)],
    }
