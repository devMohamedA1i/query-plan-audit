import json
import sqlite3

from db_query_plan_audit import audit_query, suggest_indexes
from db_query_plan_audit.cli import main


def make_conn(indexed=False):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO items VALUES (?, ?)", [(i, f"n{i}") for i in range(50)])
    if indexed:
        conn.execute("CREATE INDEX idx_items_name ON items(name)")
    conn.commit()
    return conn


def test_full_scan_flagged_then_indexed():
    conn = make_conn(indexed=False)
    report = audit_query(conn, "SELECT * FROM items WHERE name = ?", ("n7",))
    assert report["has_full_scan"] is True
    suggestions = suggest_indexes(conn, "SELECT * FROM items WHERE name = ?")
    assert any("idx_items_name" in s for s in suggestions)
    conn.execute("CREATE INDEX idx_items_name ON items(name)")
    indexed = audit_query(conn, "SELECT * FROM items WHERE name = ?", ("n7",))
    assert indexed["has_full_scan"] is False


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["has_full_scan"] is True
