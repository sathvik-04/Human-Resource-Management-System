"""
Models package for the HRMS application.

This package contains all SQLAlchemy database models used in the
Human Resource Management System, including Employee and Attendance models.
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance (shared across all models)
db = SQLAlchemy()
