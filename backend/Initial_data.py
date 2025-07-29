from flask import current_app as app
from backend.models import db
from flask_security import hash_password

# Initialize Bcrypt
datastore = app.security.datastore

with app.app_context():
    # Create all tables
    db.create_all()

    # Create a user role
    datastore.find_or_create_role(
        name="user", 
        description="Regular user permissions"
    )
    
    # Create an admin role
    datastore.find_or_create_role(
        name="admin", 
        description="Administrator permissions"
    )
    
    # Commit the role changes
    db.session.commit()
    
    # Create admin user if it doesn't exist
    if not datastore.find_user(email="admin@gmail.com"):
        datastore.create_user(
            email="admin@gmail.com",
            username="admin",
            password=hash_password("admin123"),
            roles=["admin"]  # Assign admin role directly
        ) 
        # Commit the user changes
        db.session.commit()
    

