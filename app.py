"""
HRMS Flask Application - Main Entry Point.

This is the main application module that initializes the Flask application,
configures the database, registers all blueprints (route modules), and
starts the development server.

The application follows a modular architecture with separate packages
for models (database), routes (API & pages), and templates (UI).

Usage:
    python app.py

The application will start on http://127.0.0.1:5000/ by default.

Time Complexity: O(1) for application initialization.
Space Complexity: O(1) for configuration and blueprint registration.
"""

import os

from flask import Flask
from flask_cors import CORS

from config import config_by_name
from models import db


def create_app(config_name='default'):
    """
    Application factory function.

    Creates and configures the Flask application instance with the
    specified configuration, initializes the database, and registers
    all route blueprints.

    Args:
        config_name (str): Configuration environment name.
                          Options: 'development', 'production', 'default'.
                          Defaults to 'default' (DevelopmentConfig).

    Returns:
        Flask: Configured Flask application instance.

    Time Complexity: O(1) - Fixed initialization steps.
    Space Complexity: O(1) - Fixed number of blueprints and configurations.
    """
    # Initialize Flask app
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # Initialize extensions
    db.init_app(app)
    CORS(app)

    # Register Blueprints
    from routes.home import home_bp
    from routes.employees import employees_bp
    from routes.attendance import attendance_bp
    from routes.reports import reports_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(reports_bp)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


# Create the application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))


if __name__ == '__main__':
    print("=" * 60)
    print("  HRMS - Human Resource Management System")
    print("  Running on http://127.0.0.1:5000/")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
