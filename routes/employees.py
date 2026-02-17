"""
Employee routes module for the HRMS application.

This module defines both API endpoints and page routes for employee
management, including CRUD operations (Create, Read, Update, Delete).

API Endpoints:
    - GET    /api/employees       - List all employees
    - POST   /api/employees       - Add a new employee
    - GET    /api/employees/<id>  - Get employee by ID
    - PUT    /api/employees/<id>  - Update employee by ID
    - DELETE /api/employees/<id>  - Delete employee by ID

Page Routes:
    - GET    /employees/add       - Add employee form
    - GET    /employees/<id>      - Employee detail page

Time Complexity:
    - List all employees: O(n) where n is the number of employees.
    - Get/Add/Update/Delete single: O(1) with index lookup.

Space Complexity:
    - List: O(n) for the result set.
    - Single operations: O(1).
"""

import re
from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from models import db
from models.employee import Employee

# Create Blueprint for employee routes
employees_bp = Blueprint('employees', __name__)


def validate_email(email):
    """
    Validate an email address using a regular expression.

    Args:
        email (str): The email address to validate.

    Returns:
        bool: True if the email format is valid, False otherwise.

    Time Complexity: O(n) where n is the length of the email string.
    Space Complexity: O(1) - Uses a fixed regex pattern.
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """
    Validate a phone number.

    Args:
        phone (str): The phone number to validate.

    Returns:
        bool: True if the phone format is valid, False otherwise.

    Time Complexity: O(n) where n is the length of the phone string.
    Space Complexity: O(1) - Uses a fixed regex pattern.
    """
    if not phone:
        return True  # Phone is optional
    # Allow optional leading +, followed by 7-20 characters (digits and spaces).
    pattern = r'^\+?[\d\s]{7,20}$'
    return re.match(pattern, phone) is not None


# ==================== API Endpoints ====================


@employees_bp.route('/api/employees', methods=['GET'])
def get_all_employees():
    """
    API: Retrieve the list of all employees.

    Supports optional query parameters for filtering:
        - department (str): Filter by department name.
        - is_active (bool): Filter by active status ('true'/'false').
        - search (str): Search by name or email (case-insensitive).

    Returns:
        tuple: JSON response with list of employees and HTTP 200 status.
               Response format: {"employees": [...], "total": int}

    Time Complexity: O(n) where n is the total number of employees.
                     Filtering adds O(n) string comparisons.
    Space Complexity: O(n) for the result list.
    """
    query = Employee.query

    # Optional filtering by department
    department = request.args.get('department')
    if department:
        query = query.filter(Employee.department.ilike(f'%{department}%'))

    # Optional filtering by active status
    is_active = request.args.get('is_active')
    if is_active is not None:
        query = query.filter(Employee.is_active == (is_active.lower() == 'true'))

    # Optional search by name or email
    search = request.args.get('search')
    if search:
        query = query.filter(
            db.or_(
                Employee.name.ilike(f'%{search}%'),
                Employee.email.ilike(f'%{search}%')
            )
        )

    employees = query.order_by(Employee.name).all()

    return jsonify({
        'employees': [emp.to_dict() for emp in employees],
        'total': len(employees)
    }), 200


@employees_bp.route('/api/employees', methods=['POST'])
def add_employee():
    """
    API: Add a new employee to the database.

    Expects JSON body with the following fields:
        - name (str, required): Full name of the employee.
        - email (str, required): Unique email address.
        - phone (str, optional): Contact phone number.
        - address (str, optional): Residential address.
        - designation (str, required): Job title.
        - department (str, required): Department name.
        - date_of_joining (str, optional): Date in 'YYYY-MM-DD' format.
        - salary (float, optional): Monthly salary.

    Returns:
        tuple: JSON response with created employee data and HTTP 201 status,
               or error message with HTTP 400/409 status.

    Time Complexity: O(1) for insertion (with index update for unique email).
    Space Complexity: O(1) - Creates a single Employee instance.
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    # Validate required fields
    required_fields = ['name', 'email', 'designation', 'department']
    missing_fields = [field for field in required_fields if not data.get(field)]
    if missing_fields:
        return jsonify({
            'error': f'Missing required fields: {", ".join(missing_fields)}'
        }), 400

    # Validate email format
    if not validate_email(data['email']):
        return jsonify({'error': 'Invalid email format'}), 400

    # Validate phone format
    if not validate_phone(data.get('phone', '')):
        return jsonify({'error': 'Invalid phone number format'}), 400

    # Check for duplicate email
    existing = Employee.query.filter_by(email=data['email']).first()
    if existing:
        return jsonify({'error': 'An employee with this email already exists'}), 409

    # Parse date of joining
    date_of_joining = None
    if data.get('date_of_joining'):
        try:
            date_of_joining = datetime.strptime(data['date_of_joining'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    # Create new employee instance
    employee = Employee(
        name=data['name'].strip(),
        email=data['email'].strip().lower(),
        phone=data.get('phone', '').strip() or None,
        address=data.get('address', '').strip() or None,
        designation=data['designation'].strip(),
        department=data['department'].strip(),
        date_of_joining=date_of_joining,
        salary=data.get('salary'),
    )

    try:
        db.session.add(employee)
        db.session.commit()
        return jsonify({
            'message': 'Employee added successfully',
            'employee': employee.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to add employee: {str(e)}'}), 500


@employees_bp.route('/api/employees/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):
    """
    API: Retrieve a specific employee by ID.

    Args:
        employee_id (int): The unique identifier of the employee.

    Returns:
        tuple: JSON response with employee data and HTTP 200 status,
               or error message with HTTP 404 status.

    Time Complexity: O(1) - Primary key lookup.
    Space Complexity: O(1) - Returns a single employee record.
    """
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    return jsonify({'employee': employee.to_dict()}), 200


@employees_bp.route('/api/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    """
    API: Update an existing employee's information.

    Args:
        employee_id (int): The unique identifier of the employee to update.

    Accepts JSON body with any of the employee fields to update.

    Returns:
        tuple: JSON response with updated employee data and HTTP 200 status,
               or error message with HTTP 404/400 status.

    Time Complexity: O(1) - Primary key lookup and update.
    Space Complexity: O(1) - Updates a single record.
    """
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    # Update fields if provided
    if 'name' in data:
        employee.name = data['name'].strip()
    if 'email' in data:
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        # Check for duplicate email (excluding current employee)
        existing = Employee.query.filter(
            Employee.email == data['email'].strip().lower(),
            Employee.id != employee_id
        ).first()
        if existing:
            return jsonify({'error': 'An employee with this email already exists'}), 409
        employee.email = data['email'].strip().lower()
    if 'phone' in data:
        if not validate_phone(data.get('phone', '')):
            return jsonify({'error': 'Invalid phone number format'}), 400
        employee.phone = data['phone'].strip() or None
    if 'address' in data:
        employee.address = data['address'].strip() or None
    if 'designation' in data:
        employee.designation = data['designation'].strip()
    if 'department' in data:
        employee.department = data['department'].strip()
    if 'date_of_joining' in data:
        try:
            employee.date_of_joining = datetime.strptime(
                data['date_of_joining'], '%Y-%m-%d'
            ).date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    if 'salary' in data:
        employee.salary = data['salary']
    if 'is_active' in data:
        employee.is_active = bool(data['is_active'])

    try:
        db.session.commit()
        return jsonify({
            'message': 'Employee updated successfully',
            'employee': employee.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update employee: {str(e)}'}), 500


@employees_bp.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """
    API: Delete an employee from the database.

    Args:
        employee_id (int): The unique identifier of the employee to delete.

    Returns:
        tuple: JSON response with success message and HTTP 200 status,
               or error message with HTTP 404 status.

    Time Complexity: O(1) - Primary key lookup and deletion.
    Space Complexity: O(1) - Removes a single record.
    """
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    try:
        db.session.delete(employee)
        db.session.commit()
        return jsonify({'message': f'Employee {employee.name} deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete employee: {str(e)}'}), 500


# ==================== Page Routes ====================


@employees_bp.route('/employees/add', methods=['GET', 'POST'])
def add_employee_page():
    """
    Page: Render the add employee form and handle form submission.

    GET: Renders the add employee form template.
    POST: Processes form data, validates input, creates a new employee,
          and redirects to the home page on success.

    Returns:
        str: Rendered HTML template or redirect response.

    Time Complexity: O(1) for form rendering and employee creation.
    Space Complexity: O(1) - Processes a single form submission.
    """
    if request.method == 'POST':
        # Extract form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        designation = request.form.get('designation', '').strip()
        department = request.form.get('department', '').strip()
        date_of_joining_str = request.form.get('date_of_joining', '').strip()
        salary_str = request.form.get('salary', '').strip()

        # Validate required fields
        if not all([name, email, designation, department]):
            flash('Please fill in all required fields.', 'danger')
            return render_template('employees/add.html')

        # Validate email
        if not validate_email(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('employees/add.html')

        # Check duplicate email
        if Employee.query.filter_by(email=email).first():
            flash('An employee with this email already exists.', 'danger')
            return render_template('employees/add.html')

        # Parse date
        date_of_joining = None
        if date_of_joining_str:
            try:
                date_of_joining = datetime.strptime(date_of_joining_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format.', 'danger')
                return render_template('employees/add.html')

        # Parse salary
        salary = None
        if salary_str:
            try:
                salary = float(salary_str)
            except ValueError:
                flash('Salary must be a valid number.', 'danger')
                return render_template('employees/add.html')

        # Create employee
        employee = Employee(
            name=name,
            email=email,
            phone=phone or None,
            address=address or None,
            designation=designation,
            department=department,
            date_of_joining=date_of_joining,
            salary=salary,
        )

        try:
            db.session.add(employee)
            db.session.commit()
            flash(f'Employee "{name}" added successfully!', 'success')
            return redirect(url_for('home.home'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding employee: {str(e)}', 'danger')

    return render_template('employees/add.html')


@employees_bp.route('/employees/<int:employee_id>')
def employee_detail(employee_id):
    """
    Page: Display detailed information for a specific employee.

    Shows the employee's personal details, job information, and
    attendance records in a formatted page.

    Args:
        employee_id (int): The unique identifier of the employee.

    Returns:
        str: Rendered HTML template with employee details and attendance data.

    Time Complexity: O(a) where a is the number of attendance records for the employee.
    Space Complexity: O(a) for storing attendance records.
    """
    employee = Employee.query.get_or_404(employee_id)
    attendances = sorted(employee.attendances, key=lambda a: a.date, reverse=True)

    return render_template(
        'employees/detail.html',
        employee=employee,
        attendances=attendances
    )
