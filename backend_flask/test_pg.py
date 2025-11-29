from dotenv import load_dotenv
import os
import sys

# load backend/.env
here = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
env_path = os.path.join(here, 'backend', '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)

PGUSER = os.environ.get('PGUSER')
PGHOST = os.environ.get('PGHOST')
PGDATABASE = os.environ.get('PGDATABASE')
PGPASSWORD = os.environ.get('PGPASSWORD')
PGPORT = os.environ.get('PGPORT') or '5432'

print('Using PG settings:')
print('PGUSER=', PGUSER)
print('PGHOST=', PGHOST)
print('PGDATABASE=', PGDATABASE)
print('PGPORT=', PGPORT)

try:
    import psycopg2
    from psycopg2 import sql
except Exception as e:
    print('psycopg2 not available:', e)
    sys.exit(2)

if not (PGUSER and PGHOST and PGDATABASE):
    print('Missing PG settings, cannot test connection')
    sys.exit(2)

conn = None
try:
    conn = psycopg2.connect(host=PGHOST, user=PGUSER, password=PGPASSWORD, dbname=PGDATABASE, port=PGPORT)
    print('Connected to Postgres OK')
    cur = conn.cursor()
    cur.execute("SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema');")
    tables = cur.fetchall()
    print('Tables in DB:')
    for t in tables:
        print(' -', t[0])
    cur.close()
except Exception as e:
    print('Connection error:', type(e).__name__, e)
    sys.exit(1)
finally:
    if conn:
        conn.close()
