from flask import Flask
from flask_cors import CORS
from flask_security import Security, SQLAlchemyUserDatastore
from flask_mail import Mail
from backend.config import DevelopmentConfig
from backend.models import db, User, Role
from backend.tasks.celery_worker import make_celery
from backend.utils import cache

def create_app():
    app = Flask(__name__, )
    CORS(app, resources={r"/*": {"origins": "*"}}) 
    
    # Load configuration from the Config class
    app.config.from_object(DevelopmentConfig)

    # Initialize the database
    db.init_app(app)

    # Initialize Flask-Mail
    mail = Mail(app)

    # Initialize Flask-Caching
    cache.init_app(app) 

    # Initialize Flask-Security
    datastore = SQLAlchemyUserDatastore(db, User, Role)
    app.security = Security(app, datastore=datastore, register_blueprint=False)

    return app

app = create_app()
celery = make_celery(app)

# # Initialize the database and routes
with app.app_context():
    import backend.Initial_data
    import backend.routes

if __name__ == '__main__':
    app.run()