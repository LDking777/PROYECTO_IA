from dotenv import load_dotenv
import os

here = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
env_path = os.path.join(here, 'backend', '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)

PGUSER = os.environ.get('PGUSER')
PGHOST = os.environ.get('PGHOST')
PGDATABASE = os.environ.get('PGDATABASE')
PGPASSWORD = os.environ.get('PGPASSWORD')
PGPORT = os.environ.get('PGPORT') or '5432'

import psycopg2

conn = psycopg2.connect(host=PGHOST, user=PGUSER, password=PGPASSWORD, dbname=PGDATABASE, port=PGPORT)
cur = conn.cursor()
for table in ('companies','inventories'):
    print('\nColumns for', table)
    cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name=%s;", (table,))
    for col in cur.fetchall():
        print(' -', col[0], col[1])

    try:
        cur.execute(f'SELECT * FROM {table} LIMIT 3')
        rows = cur.fetchall()
        print('\nSample rows:')
        for r in rows:
            print(r)
    except Exception as e:
        print('Error fetching rows:', e)

cur.close()
conn.close()
