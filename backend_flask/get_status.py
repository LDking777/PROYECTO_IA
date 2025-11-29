import sys
from urllib import request, error
url = 'http://127.0.0.1:5000/api/model/status'
try:
    r = request.urlopen(url, timeout=5)
    print(r.read().decode())
except error.HTTPError as e:
    print('STATUS', e.code)
    try:
        print(e.read().decode())
    except Exception:
        pass
except Exception as e:
    print('ERR', e)
