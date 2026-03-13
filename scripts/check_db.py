#!/usr/bin/env python3
"""Inspect `sql/normalized.db` contents."""
import sqlite3
from pathlib import Path

db_path = Path(__file__).parent.parent / "sql" / "normalized.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [r[0] for r in cur.fetchall()]
print("=== TABLES ===")
for t in tables:
    print(t)
print()

for name in tables:
    cur.execute(f'SELECT COUNT(*) FROM "{name}"')
    count = cur.fetchone()[0]
    cur.execute(f'PRAGMA table_info("{name}")')
    cols = [r[1] for r in cur.fetchall()]
    print(f"=== {name} ({count} rows) ===")
    print("Columns:", cols)
    cur.execute(f'SELECT * FROM "{name}" LIMIT 3')
    rows = cur.fetchall()
    for row in rows:
        print("  ", row)
    if count > 3:
        print("  ...")
    print()

conn.close()
print("OK: Database inspection complete")
