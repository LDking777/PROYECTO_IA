import sqlite3
import os

DB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data.sqlite'))
print('DB path:', DB)
if not os.path.exists(DB):
    print('Database file not found')
else:
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    # list tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [r[0] for r in cur.fetchall()]
    print('Tables:', tables)
    if 'users' in tables:
        cur.execute('SELECT id, username, email, created_at FROM users')
        rows = cur.fetchall()
        print('Users:')
        for r in rows:
            print(r)
    else:
        print('No users table present')
    conn.close()
