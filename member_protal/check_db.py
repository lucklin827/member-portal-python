import sqlite3

conn = sqlite3.connect("app_extra.db")
tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()
print("資料表：", tables)
for (name,) in tables:
    print(name, "結構：", conn.execute(f"PRAGMA table_info({name})").fetchall())
conn.close()