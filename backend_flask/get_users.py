import json
from urllib import request, error

URL = 'http://127.0.0.1:5000/api/users/'
try:
    with request.urlopen(URL) as resp:
        body = resp.read().decode('utf-8')
        print('STATUS', resp.status)
        print(json.dumps(json.loads(body), indent=2, ensure_ascii=False))
except error.HTTPError as e:
    print('HTTPError', e.code, e.reason)
    try:
        print(e.read().decode('utf-8'))
    except:
        pass
except Exception as e:
    print('Error:', e)
