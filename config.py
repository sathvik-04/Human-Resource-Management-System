"""
Configuration module for the HRMS Flask application.

This module defines configuration classes for different environments
(development, testing, production). The configuration includes database
URI, secret key, and other Flask settings.

Time Complexity: O(1) - Configuration loading is constant time.
Space Complexity: O(1) - Fixed number of configuration variables.
"""

import os

# Base directory of the application
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base configuration class.

    Contains default configuration values shared across all environments.

    Attributes:
        SECRET_KEY (str): Secret key for session management and CSRF protection.
        SQLALCHEMY_DATABASE_URI (str): Database connection URI (SQLite by default).
        SQLALCHEMY_TRACK_MODIFICATIONS (bool): Disable modification tracking for performance.
    """

    SECRET_KEY = os.environ.get('SECRET_KEY', 'hrms-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "hrms.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """
    Development configuration.

    Enables debug mode for auto-reloading and detailed error pages.

    Attributes:
        DEBUG (bool): Enable Flask debug mode.
    """

    DEBUG = True


class ProductionConfig(Config):
    """
    Production configuration.

    Disables debug mode for security and performance.

    Attributes:
        DEBUG (bool): Disable Flask debug mode.
    """

    DEBUG = False


# Configuration dictionary for easy environment switching
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
