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

print('Connecting to', PGHOST, PGDATABASE)
try:
    import psycopg2
except Exception as e:
    print('psycopg2 not found:', e)
    raise

conn = psycopg2.connect(host=PGHOST, user=PGUSER, password=PGPASSWORD, dbname=PGDATABASE, port=PGPORT)
cur = conn.cursor()
# list columns
cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name='users';")
cols = cur.fetchall()
print('Columns for users:')
for c in cols:
    print(' -', c[0], c[1])

# show first 5 rows
try:
    cur.execute('SELECT * FROM users LIMIT 5;')
    rows = cur.fetchall()
    print('\nSample rows (first 5):')
    for r in rows:
        print(r)
except Exception as e:
    print('Error reading rows:', e)

cur.close()
conn.close()
