"""WSGI entrypoint for development/production servers.

Expose `app` variable for WSGI servers (gunicorn, waitress...).
"""
from backend_flask import create_app

# default create app in development mode
app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
