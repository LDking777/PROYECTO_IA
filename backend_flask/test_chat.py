import sys
try:
    import requests
except Exception:
    requests = None

url = 'http://127.0.0.1:5000/chat'
data = {'message': 'Hola desde test_chat.py'}

if requests:
    try:
        r = requests.post(url, data=data, timeout=10)
        print('STATUS', r.status_code)
        print('HEADERS', r.headers)
        print('BODY')
        print(r.text)
    except Exception as e:
        print('REQUEST ERROR:', e)
        sys.exit(2)
else:
    # fallback to urllib
    try:
        from urllib import parse, request as urllib_request
        body = parse.urlencode(data).encode()
        req = urllib_request.Request(url, data=body, headers={'Content-Type':'application/x-www-form-urlencoded'})
        try:
            with urllib_request.urlopen(req, timeout=10) as resp:
                print('STATUS', resp.getcode())
                print('HEADERS', dict(resp.getheaders()))
                print('BODY')
                print(resp.read().decode())
        except Exception as e:
            # try to extract body from HTTPError
            try:
                from urllib.error import HTTPError
                if isinstance(e, HTTPError):
                    body = e.read().decode(errors='replace')
                    print('STATUS', e.code)
                    print('BODY')
                    print(body)
                else:
                    raise
            except Exception as e2:
                print('URLOPEN ERROR:', e2)
                sys.exit(3)
    except Exception as e:
        print('URLOPEN ERROR:', e)
        sys.exit(3)
