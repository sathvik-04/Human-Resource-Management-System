"""
Attendance routes module for the HRMS application.

This module defines API endpoints for attendance tracking, including
marking attendance (check-in/check-out) and retrieving attendance records.

API Endpoints:
    - POST /api/attendance              - Mark attendance for an employee
    - GET  /api/attendance/<employee_id> - Get attendance records for an employee

Page Routes:
    - POST /attendance/mark             - Mark attendance via form submission

Time Complexity:
    - Mark attendance: O(1) - Single record insertion with unique constraint check.
    - Get attendance: O(a) where a is the number of attendance records.

Space Complexity:
    - O(a) for the attendance result set.
"""

from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, request, url_for

from models import db
from models.attendance import Attendance
from models.employee import Employee

# Create Blueprint for attendance routes
attendance_bp = Blueprint('attendance', __name__)


@attendance_bp.route('/api/attendance', methods=['POST'])
def mark_attendance():
    """
    API: Mark attendance for a specific employee on a given date.

    Expects JSON body with the following fields:
        - employee_id (int, required): ID of the employee.
        - date (str, required): Attendance date in 'YYYY-MM-DD' format.
        - in_time (str, optional): Check-in time in 'HH:MM' format.
        - out_time (str, optional): Check-out time in 'HH:MM' format.
        - status (str, optional): Attendance status ('Present', 'Absent',
                                  'Half-Day', 'Late'). Defaults to 'Present'.

    Returns:
        tuple: JSON response with attendance data and HTTP 201 status,
               or error message with HTTP 400/404/409 status.

    Time Complexity: O(1) - Single record insertion with constraint check.
    Space Complexity: O(1) - Creates a single Attendance instance.
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    # Validate required fields
    if not data.get('employee_id'):
        return jsonify({'error': 'employee_id is required'}), 400
    if not data.get('date'):
        return jsonify({'error': 'date is required'}), 400

    # Verify employee exists
    employee = Employee.query.get(data['employee_id'])
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    # Parse date
    try:
        attendance_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    # Check for existing attendance on the same date
    existing = Attendance.query.filter_by(
        employee_id=data['employee_id'],
        date=attendance_date
    ).first()

    if existing:
        # Update existing attendance record (e.g., adding out_time)
        if data.get('in_time'):
            try:
                existing.in_time = datetime.strptime(data['in_time'], '%H:%M').time()
            except ValueError:
                return jsonify({'error': 'Invalid in_time format. Use HH:MM'}), 400
        if data.get('out_time'):
            try:
                existing.out_time = datetime.strptime(data['out_time'], '%H:%M').time()
            except ValueError:
                return jsonify({'error': 'Invalid out_time format. Use HH:MM'}), 400
        if data.get('status'):
            existing.status = data['status']

        try:
            db.session.commit()
            return jsonify({
                'message': 'Attendance updated successfully',
                'attendance': existing.to_dict()
            }), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': f'Failed to update attendance: {str(e)}'}), 500

    # Parse times
    in_time = None
    out_time = None

    if data.get('in_time'):
        try:
            in_time = datetime.strptime(data['in_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid in_time format. Use HH:MM'}), 400

    if data.get('out_time'):
        try:
            out_time = datetime.strptime(data['out_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid out_time format. Use HH:MM'}), 400

    # Validate out_time is after in_time
    if in_time and out_time and out_time <= in_time:
        return jsonify({'error': 'out_time must be after in_time'}), 400

    # Determine status
    status = data.get('status', 'Present')
    valid_statuses = ['Present', 'Absent', 'Half-Day', 'Late']
    if status not in valid_statuses:
        return jsonify({
            'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
        }), 400

    # Create new attendance record
    attendance = Attendance(
        employee_id=data['employee_id'],
        date=attendance_date,
        in_time=in_time,
        out_time=out_time,
        status=status,
    )

    try:
        db.session.add(attendance)
        db.session.commit()
        return jsonify({
            'message': 'Attendance marked successfully',
            'attendance': attendance.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to mark attendance: {str(e)}'}), 500


@attendance_bp.route('/api/attendance/<int:employee_id>', methods=['GET'])
def get_attendance(employee_id):
    """
    API: Retrieve attendance details for a specific employee.

    Supports optional query parameters for filtering:
        - from_date (str): Start date filter in 'YYYY-MM-DD' format.
        - to_date (str): End date filter in 'YYYY-MM-DD' format.
        - status (str): Filter by attendance status.
        - month (str): Filter by month in 'YYYY-MM' format.

    Args:
        employee_id (int): The unique identifier of the employee.

    Returns:
        tuple: JSON response with attendance records and HTTP 200 status,
               or error message with HTTP 404 status.

    Time Complexity: O(a) where a is the number of attendance records
                     for the employee (after filtering).
    Space Complexity: O(a) for the result set.
    """
    # Verify employee exists
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    query = Attendance.query.filter_by(employee_id=employee_id)

    # Optional date range filtering
    from_date = request.args.get('from_date')
    if from_date:
        try:
            from_dt = datetime.strptime(from_date, '%Y-%m-%d').date()
            query = query.filter(Attendance.date >= from_dt)
        except ValueError:
            return jsonify({'error': 'Invalid from_date format. Use YYYY-MM-DD'}), 400

    to_date = request.args.get('to_date')
    if to_date:
        try:
            to_dt = datetime.strptime(to_date, '%Y-%m-%d').date()
            query = query.filter(Attendance.date <= to_dt)
        except ValueError:
            return jsonify({'error': 'Invalid to_date format. Use YYYY-MM-DD'}), 400

    # Optional month filtering
    month = request.args.get('month')
    if month:
        try:
            month_dt = datetime.strptime(month, '%Y-%m')
            from datetime import date
            import calendar
            last_day = calendar.monthrange(month_dt.year, month_dt.month)[1]
            query = query.filter(
                Attendance.date >= date(month_dt.year, month_dt.month, 1),
                Attendance.date <= date(month_dt.year, month_dt.month, last_day)
            )
        except ValueError:
            return jsonify({'error': 'Invalid month format. Use YYYY-MM'}), 400

    # Optional status filtering
    status = request.args.get('status')
    if status:
        query = query.filter(Attendance.status == status)

    attendances = query.order_by(Attendance.date.desc()).all()

    # Calculate summary statistics
    total_records = len(attendances)
    present_count = sum(1 for a in attendances if a.status == 'Present')
    absent_count = sum(1 for a in attendances if a.status == 'Absent')
    late_count = sum(1 for a in attendances if a.status == 'Late')
    half_day_count = sum(1 for a in attendances if a.status == 'Half-Day')

    total_hours = sum(
        a.working_hours for a in attendances if a.working_hours is not None
    )

    return jsonify({
        'employee': employee.to_dict(),
        'attendance': [a.to_dict() for a in attendances],
        'summary': {
            'total_records': total_records,
            'present': present_count,
            'absent': absent_count,
            'late': late_count,
            'half_day': half_day_count,
            'total_working_hours': round(total_hours, 2),
        }
    }), 200


# ==================== Page Routes ====================


@attendance_bp.route('/attendance/mark', methods=['POST'])
def mark_attendance_form():
    """
    Page: Handle attendance marking via HTML form submission.

    Processes the attendance form data submitted from the employee
    detail page and redirects back with a success/error flash message.

    Returns:
        Response: Redirect to the employee detail page.

    Time Complexity: O(1) - Single record creation.
    Space Complexity: O(1) - Processes a single form submission.
    """
    employee_id = request.form.get('employee_id')
    date_str = request.form.get('date', '').strip()
    in_time_str = request.form.get('in_time', '').strip()
    out_time_str = request.form.get('out_time', '').strip()
    status = request.form.get('status', 'Present')

    if not employee_id or not date_str:
        flash('Employee ID and date are required.', 'danger')
        return redirect(url_for('employees.employee_detail', employee_id=employee_id or 1))

    # Parse date
    try:
        attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        flash('Invalid date format.', 'danger')
        return redirect(url_for('employees.employee_detail', employee_id=employee_id))

    # Parse times
    in_time = None
    out_time = None
    if in_time_str:
        try:
            in_time = datetime.strptime(in_time_str, '%H:%M').time()
        except ValueError:
            flash('Invalid check-in time format.', 'danger')
            return redirect(url_for('employees.employee_detail', employee_id=employee_id))

    if out_time_str:
        try:
            out_time = datetime.strptime(out_time_str, '%H:%M').time()
        except ValueError:
            flash('Invalid check-out time format.', 'danger')
            return redirect(url_for('employees.employee_detail', employee_id=employee_id))

    # Validate out_time > in_time
    if in_time and out_time and out_time <= in_time:
        flash('Check-out time must be after check-in time.', 'danger')
        return redirect(url_for('employees.employee_detail', employee_id=employee_id))

    # Check for existing record
    existing = Attendance.query.filter_by(
        employee_id=employee_id,
        date=attendance_date
    ).first()

    if existing:
        # Update existing record
        if in_time:
            existing.in_time = in_time
        if out_time:
            existing.out_time = out_time
        existing.status = status
        flash('Attendance updated successfully!', 'success')
    else:
        # Create new record
        attendance = Attendance(
            employee_id=employee_id,
            date=attendance_date,
            in_time=in_time,
            out_time=out_time,
            status=status,
        )
        db.session.add(attendance)

    try:
        db.session.commit()
        if not existing:
            flash('Attendance marked successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error marking attendance: {str(e)}', 'danger')

    return redirect(url_for('employees.employee_detail', employee_id=employee_id))
