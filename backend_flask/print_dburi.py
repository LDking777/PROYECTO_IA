from . import create_app

if __name__ == '__main__':
    app = create_app()
    print('SQLALCHEMY_DATABASE_URI =', app.config.get('SQLALCHEMY_DATABASE_URI'))
