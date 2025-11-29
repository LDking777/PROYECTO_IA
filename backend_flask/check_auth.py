import json
from urllib import request, error

BASE = 'http://127.0.0.1:5000/api'

def post(path, payload):
    url = BASE + path
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            print(f"{resp.status} {resp.reason} - {url}\n{body}\n")
            return resp.status, body
    except error.HTTPError as e:
        body = e.read().decode('utf-8')
        print(f"HTTPError {e.code} {e.reason} - {url}\n{body}\n")
        return e.code, body
    except Exception as e:
        print('Error:', e)
        return None, str(e)

if __name__ == '__main__':
    print('Attempting register...')
    status, body = post('/auth/register', {'username': 'testuser', 'email': 'testuser@example.com', 'password': 'secret123'})

    print('Attempting login with correct credentials...')
    status, body = post('/auth/login', {'email': 'testuser@example.com', 'password': 'secret123'})

    print('Attempting login with wrong password...')
    status, body = post('/auth/login', {'email': 'testuser@example.com', 'password': 'wrongpass'})
