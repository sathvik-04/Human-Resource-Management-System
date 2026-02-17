"""
Employee model module for the HRMS application.

This module defines the Employee database model with attributes such as
name, email, designation, department, date of joining, salary, and more.
It provides serialization methods for API responses.

Time Complexity:
    - to_dict(): O(1) - Constant time serialization of fixed fields.
    - Database queries use indexed lookups where applicable.

Space Complexity:
    - O(1) per Employee instance (fixed number of attributes).
"""

from datetime import datetime, timezone

from models import db


class Employee(db.Model):
    """
    Employee database model.

    Represents an employee in the HRMS system with personal information,
    job details, and a relationship to attendance records.

    Attributes:
        id (int): Primary key, auto-incremented unique identifier.
        name (str): Full name of the employee (required, max 100 chars).
        email (str): Email address of the employee (required, unique, max 120 chars).
        phone (str): Contact phone number (optional, max 20 chars).
        address (str): Residential address (optional, max 255 chars).
        designation (str): Job title/designation (required, max 100 chars).
        department (str): Department the employee belongs to (required, max 100 chars).
        date_of_joining (date): Date when the employee joined the organization.
        salary (float): Monthly salary of the employee (optional).
        is_active (bool): Whether the employee is currently active (default True).
        created_at (datetime): Timestamp of when the record was created.
        updated_at (datetime): Timestamp of the last update to the record.
        attendances (list): Relationship to Attendance records.
    """

    __tablename__ = 'employees'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    designation = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    date_of_joining = db.Column(db.Date, nullable=False, default=datetime.now(timezone.utc).date)
    salary = db.Column(db.Float, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationship to Attendance model (one-to-many)
    attendances = db.relationship(
        'Attendance', backref='employee', lazy=True, cascade='all, delete-orphan'
    )

    def to_dict(self):
        """
        Serialize the Employee instance to a dictionary.

        Returns:
            dict: A dictionary representation of the employee with all
                  attributes formatted for JSON API responses.

        Time Complexity: O(1) - Fixed number of fields to serialize.
        Space Complexity: O(1) - Output dictionary has fixed size.
        """
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'designation': self.designation,
            'department': self.department,
            'date_of_joining': (
                self.date_of_joining.strftime('%Y-%m-%d') if self.date_of_joining else None
            ),
            'salary': self.salary,
            'is_active': self.is_active,
            'created_at': (
                self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
            ),
            'updated_at': (
                self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
            ),
        }

    def __repr__(self):
        """
        Return a string representation of the Employee instance.

        Returns:
            str: A readable string showing the employee's name and department.
        """
        return f'<Employee {self.name} ({self.department})>'
