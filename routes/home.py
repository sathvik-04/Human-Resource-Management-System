"""
Home routes module for the HRMS application.

This module defines the home page route that displays a welcome message
and the list of all employees in the system.

Time Complexity:
    - home(): O(n) where n is the number of employees in the database.
Space Complexity:
    - home(): O(n) for storing the list of employees in memory.
"""

from flask import Blueprint, render_template

from models.employee import Employee

# Create Blueprint for home routes
home_bp = Blueprint('home', __name__)


@home_bp.route('/')
def home():
    """
    Render the home page with a welcome message and employee list.

    Retrieves all employees from the database, ordered by name,
    and renders them on the home page template.

    Returns:
        str: Rendered HTML template for the home page.

    Time Complexity: O(n log n) - Database query with ordering by name.
    Space Complexity: O(n) - Stores all employee records in memory.
    """
    employees = Employee.query.order_by(Employee.name).all()
    total_employees = len(employees)
    active_employees = sum(1 for emp in employees if emp.is_active)

    return render_template(
        'home.html',
        employees=employees,
        total_employees=total_employees,
        active_employees=active_employees
    )
