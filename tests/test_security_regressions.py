import sqlite3

from db_query_plan_audit.core import suggest_indexes


def test_handles_quoted_index_names_safely():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER, email TEXT)")
    conn.execute('CREATE INDEX "idx""odd" ON items (email)')
    assert suggest_indexes(conn, "SELECT * FROM items WHERE email = 'a'") == []
