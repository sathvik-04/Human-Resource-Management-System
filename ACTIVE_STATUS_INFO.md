# How the "Inactive" Function Works

The **Inactive Function** in this HRMS is managed through the `is_active` field in the database.

## 1. Default State
- Every new employee is created with `is_active = True` by default.
- This is defined in `models/employee.py`:
  ```python
  is_active = db.Column(db.Boolean, default=True, nullable=False)
  ```

## 2. API & Filtering
- **Filtering**: You can filter the employee list by status:
  - Active Only: `GET /api/employees?is_active=true`
  - Inactive Only: `GET /api/employees?is_active=false`
- **Updating**: To mark an employee as inactive (e.g., if they leave), use the Update API:
  - `PUT /api/employees/<id>` with body `{ "is_active": false }`

## 3. Reporting
- The **Department Report** explicitly counts active vs. total employees.
- The "Active Employees" chart and table column only include employees where `is_active` is true.

## Note
- There is currently no UI toggle for this (it's API-driven), but it is fully supported in the backend and database.
