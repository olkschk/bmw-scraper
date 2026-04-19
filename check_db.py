import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("bmw_cars.db")
rows = conn.execute("SELECT * FROM cars LIMIT 5").fetchall()
for r in rows:
    print(r)
print("Total:", conn.execute("SELECT COUNT(*) FROM cars").fetchone()[0])
conn.close()