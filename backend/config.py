import os

class Config(object):
    # Flask configuration
    DEBUG = False
    TESTING = False

class DevelopmentConfig(Config):
    # Database configuration
    DEBUG = True
    SQLALCHEMY_DATABASE_URI ='sqlite:///parking.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Flask-Security configuration
    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY', 'vehicle_parking_app_secret_v2')
    SECURITY_PASSWORD_HASH = os.environ.get("SECURITY_PASSWORD_HASH", 'bcrypt')
    SECURITY_PASSWORD_SALT =  os.environ.get("SECURITY_PASSWORD_SALT",'vehicle_parking_app_salt')

    # Flask-token-header configuration
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authorization'

    WTF_CSRF_ENABLED = False
    
    # Flask-Mail (MailHog)
    MAIL_SERVER = 'localhost'
    MAIL_PORT = 1025
    MAIL_USERNAME = 'your-email@gmail.com' 
    MAIL_PASSWORD = 'your-app-password'
    MAIL_USE_TLS = False
    MAIL_USE_SSL = False
    MAIL_DEFAULT_SENDER = 'noreply@yourapp.com'

    # # Flask-Caching Configuration
    CACHE_TYPE = 'RedisCache'
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes default
    CACHE_REDIS_HOST = 'localhost'
    CACHE_REDIS_PORT = 6380
    CACHE_REDIS_DB = 1
    CACHE_KEY_PREFIX = 'parking_app:'
    


    