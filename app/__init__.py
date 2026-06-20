from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Initialize the SQLAlchemy extension at the module level
# to prevent circular imports with models and routes.
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    
    # Secret key for session management (used by the shopping cart)
    app.config['SECRET_KEY'] = 'super-secret-key-for-internship-project'
    
    # Configure SQLite database file path. 
    # flask-sqlalchemy automatically creates this in the 'instance' folder.
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Bind the database instance to the Flask app
    db.init_app(app)

    # Import and register the Blueprint containing all routes
    from .routes import main_bp
    app.register_blueprint(main_bp)

    # Create database tables if they do not exist
    with app.app_context():
        db.create_all()

    return app
