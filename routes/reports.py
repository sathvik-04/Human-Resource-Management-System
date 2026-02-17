"""
Reports routes module for the HRMS application.

This module defines routes for generating and displaying reports,
including department-wise employee count reports with chart data.

API Endpoints:
    - GET /api/reports/department - Department statistics (JSON)

Page Routes:
    - GET /reports/department     - Department report page with charts

Time Complexity:
    - Department report: O(n) where n is the number of employees
      (requires full table scan for GROUP BY).

Space Complexity:
    - O(d) where d is the number of unique departments.
"""

from flask import Blueprint, jsonify, render_template

from models import db
from models.employee import Employee
from models.attendance import Attendance

# Create Blueprint for report routes
reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/api/reports/department')
def department_stats_api():
    """
    API: Retrieve department-wise employee statistics.

    Returns a JSON response with the count of employees in each department,
    along with additional statistics such as average salary per department.

    Returns:
        tuple: JSON response with department statistics and HTTP 200 status.
               Response format:
               {
                   "departments": [
                       {
                           "department": str,
                           "total_employees": int,
                           "active_employees": int,
                           "avg_salary": float
                       }
                   ],
                   "total_departments": int,
                   "total_employees": int
               }

    Time Complexity: O(n) where n is total number of employees.
                     GROUP BY operation is O(n) with hash aggregation.
    Space Complexity: O(d) where d is the number of unique departments.
    """
    # Get department-wise employee count using SQLAlchemy
    department_data = db.session.query(
        Employee.department,
        db.func.count(Employee.id).label('total_employees'),
        db.func.sum(db.case((Employee.is_active == True, 1), else_=0)).label('active_employees'),
        db.func.avg(Employee.salary).label('avg_salary')
    ).group_by(Employee.department).order_by(Employee.department).all()

    departments = []
    for dept in department_data:
        departments.append({
            'department': dept.department,
            'total_employees': dept.total_employees,
            'active_employees': dept.active_employees,
            'avg_salary': round(dept.avg_salary, 2) if dept.avg_salary else 0,
        })

    total_employees = sum(d['total_employees'] for d in departments)

    return jsonify({
        'departments': departments,
        'total_departments': len(departments),
        'total_employees': total_employees,
    }), 200


@reports_bp.route('/reports/department')
def department_report():
    """
    Page: Display a department-wise employee count report with charts.

    Renders a report page showing the distribution of employees across
    departments using both charts (via Chart.js) and data tables.

    Returns:
        str: Rendered HTML template with department report data.

    Time Complexity: O(n) where n is the total number of employees.
    Space Complexity: O(d) where d is the number of unique departments.
    """
    # Get department statistics
    department_data = db.session.query(
        Employee.department,
        db.func.count(Employee.id).label('total_employees'),
        db.func.sum(db.case((Employee.is_active == True, 1), else_=0)).label('active_employees'),
        db.func.avg(Employee.salary).label('avg_salary')
    ).group_by(Employee.department).order_by(Employee.department).all()

    departments = []
    labels = []
    counts = []
    active_counts = []

    for dept in department_data:
        departments.append({
            'department': dept.department,
            'total_employees': dept.total_employees,
            'active_employees': int(dept.active_employees or 0),
            'avg_salary': round(dept.avg_salary, 2) if dept.avg_salary else 0,
        })
        labels.append(dept.department)
        counts.append(dept.total_employees)
        active_counts.append(dept.active_employees)

    total_employees = sum(counts)
    total_departments = len(departments)

    # Get attendance summary
    attendance_stats = db.session.query(
        Attendance.status,
        db.func.count(Attendance.id).label('count')
    ).group_by(Attendance.status).all()

    attendance_summary = {stat.status: stat.count for stat in attendance_stats}

    return render_template(
        'reports/department.html',
        departments=departments,
        labels=labels,
        counts=counts,
        active_counts=active_counts,
        total_employees=total_employees,
        total_departments=total_departments,
        attendance_summary=attendance_summary,
    )
