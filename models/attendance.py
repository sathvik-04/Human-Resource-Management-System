"""
Attendance model module for the HRMS application.

This module defines the Attendance database model for tracking employee
attendance with in-time, out-time, working hours calculation, and status.

Time Complexity:
    - to_dict(): O(1) - Constant time serialization.
    - working_hours property: O(1) - Simple arithmetic calculation.

Space Complexity:
    - O(1) per Attendance instance (fixed number of attributes).
"""

from datetime import datetime, timezone

from models import db


class Attendance(db.Model):
    """
    Attendance database model.

    Tracks daily attendance for employees including check-in time,
    check-out time, calculated working hours, and attendance status.

    Attributes:
        id (int): Primary key, auto-incremented unique identifier.
        employee_id (int): Foreign key reference to the Employee model.
        date (date): The date of the attendance record.
        in_time (time): Check-in time of the employee.
        out_time (time): Check-out time of the employee (nullable).
        status (str): Attendance status - 'Present', 'Absent', 'Half-Day', or 'Late'.
        created_at (datetime): Timestamp of when the record was created.

    Constraints:
        - Unique constraint on (employee_id, date) to prevent duplicate
          attendance entries for the same employee on the same day.
    """

    __tablename__ = 'attendance'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(
        db.Integer, db.ForeignKey('employees.id'), nullable=False
    )
    date = db.Column(db.Date, nullable=False)
    in_time = db.Column(db.Time, nullable=True)
    out_time = db.Column(db.Time, nullable=True)
    status = db.Column(
        db.String(20), nullable=False, default='Present'
    )
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Unique constraint: one attendance record per employee per day
    __table_args__ = (
        db.UniqueConstraint('employee_id', 'date', name='uq_employee_date'),
    )

    @property
    def working_hours(self):
        """
        Calculate the total working hours for this attendance record.

        Computes the difference between out_time and in_time in hours.
        Returns None if either time is not recorded.

        Returns:
            float or None: Working hours rounded to 2 decimal places,
                           or None if times are incomplete.

        Time Complexity: O(1) - Simple arithmetic operation.
        Space Complexity: O(1) - Returns a single float value.
        """
        if self.in_time and self.out_time:
            today = datetime.now(timezone.utc).date()
            dt_in = datetime.combine(today, self.in_time)
            dt_out = datetime.combine(today, self.out_time)
            delta = dt_out - dt_in
            return round(delta.total_seconds() / 3600, 2)
        return None

    def to_dict(self):
        """
        Serialize the Attendance instance to a dictionary.

        Returns:
            dict: A dictionary representation of the attendance record
                  formatted for JSON API responses. Includes calculated
                  working hours.

        Time Complexity: O(1) - Fixed number of fields to serialize.
        Space Complexity: O(1) - Output dictionary has fixed size.
        """
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.name if self.employee else None,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'in_time': self.in_time.strftime('%H:%M') if self.in_time else None,
            'out_time': self.out_time.strftime('%H:%M') if self.out_time else None,
            'working_hours': self.working_hours,
            'status': self.status,
            'created_at': (
                self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
            ),
        }

    def __repr__(self):
        """
        Return a string representation of the Attendance instance.

        Returns:
            str: A readable string showing the employee ID, date, and status.
        """
        return f'<Attendance Employee:{self.employee_id} Date:{self.date} Status:{self.status}>'
