"""CLI for db-query-plan-audit."""

from __future__ import annotations

import argparse
import json
import sqlite3

from . import __version__
from .core import audit_query, suggest_indexes


def build_parser():
    p = argparse.ArgumentParser(prog="db-query-plan-audit", description="Query plan audit demo.")
    p.add_argument("--db", default=":memory:")
    p.add_argument("query", nargs="?", default="SELECT * FROM items WHERE name = ?")
    p.add_argument("--params", nargs="*", default=["widget"])
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = sqlite3.connect(args.db)
    conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany(
        "INSERT OR IGNORE INTO items VALUES (?, ?)", [(i, f"item-{i}") for i in range(20)]
    )
    conn.commit()
    result = audit_query(conn, args.query, tuple(args.params))
    result["suggestions"] = suggest_indexes(conn, args.query)
    conn.close()
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
