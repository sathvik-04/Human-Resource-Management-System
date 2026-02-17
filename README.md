# HRMS - Human Resource Management System

A **Basic HRMS (Human Resource Management System)** built with **Flask**, **SQLAlchemy**, and **Bootstrap 5**. This application provides functionalities for employee management, attendance tracking, and department-level reporting.

---

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Screenshots](#screenshots)

---

## ✨ Features

### Employee Management
- Add, view, update, and delete employees
- Employee details: name, email, phone, address, designation, department, date of joining, salary
- Search and filter employees by name, email, department, or active status
- Input validation (email format, phone format, duplicate checks)

### Attendance Tracking
- Mark daily attendance with check-in and check-out times
- Track attendance status: Present, Absent, Half-Day, Late
- Automatic working hours calculation
- Attendance history with date range and month filtering
- Summary statistics (total present, absent, late, total working hours)

### Reporting
- Department-wise employee count with interactive bar and doughnut charts (Chart.js)
- Average salary per department
- Active vs total employee breakdown
- Attendance status summary
- Percentage distribution with visual progress bars

### Extra Features
- **RESTful API**: Full CRUD API endpoints for integration
- **Search & Filter**: Real-time client-side search + server-side filtering
- **Responsive Design**: Mobile-friendly UI with Bootstrap 5
- **Input Validation**: Both client-side and server-side validation
- **Flash Messages**: User-friendly success/error notifications
- **Working Hours Calculation**: Automatic computation from in/out times
- **Time/Space Complexity**: Documented for all functions (bonus requirement)

---

## 📁 Project Structure

```
Human Resource Management System/
├── app.py                          # Main application entry point (Flask app factory)
├── config.py                       # Configuration classes (Dev/Prod environments)
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation (this file)
├── models/
│   ├── __init__.py                 # SQLAlchemy DB instance initialization
│   ├── employee.py                 # Employee database model
│   └── attendance.py               # Attendance database model
├── routes/
│   ├── __init__.py                 # Routes package
│   ├── home.py                     # Home page route (GET /)
│   ├── employees.py                # Employee CRUD API + page routes
│   ├── attendance.py               # Attendance API + page routes
│   └── reports.py                  # Department report routes
├── templates/
│   ├── base.html                   # Base layout (navbar, footer, flash messages)
│   ├── home.html                   # Home page (hero section + employee table)
│   ├── employees/
│   │   ├── add.html                # Add employee form
│   │   └── detail.html             # Employee details + attendance
│   └── reports/
│       └── department.html         # Department report with Chart.js charts
└── static/
    └── css/
        └── style.css               # Custom CSS styles
```

---

## 🛠 Tech Stack

| Component       | Technology                        |
|----------------|-----------------------------------|
| **Backend**    | Python 3.x, Flask 3.0             |
| **ORM**        | SQLAlchemy (via Flask-SQLAlchemy)  |
| **Database**   | SQLite (file-based, no setup)     |
| **Frontend**   | HTML5, Bootstrap 5.3, Chart.js    |
| **Icons**      | Bootstrap Icons                   |
| **Typography** | Google Fonts (Inter)              |
| **CORS**       | Flask-CORS                        |

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Navigate to the project directory:**
   ```bash
   cd "Human Resource Management System"
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## ▶️ Running the Application

```bash
py app.py
```

The application will start on **http://127.0.0.1:5000/**

Open this URL in your web browser to access the HRMS.

---

## 🔌 API Endpoints

### Employee APIs

| Method   | Endpoint                  | Description                     |
|----------|---------------------------|---------------------------------|
| `GET`    | `/api/employees`          | List all employees (supports `?search=`, `?department=`, `?is_active=`) |
| `POST`   | `/api/employees`          | Add a new employee (JSON body)  |
| `GET`    | `/api/employees/<id>`     | Get employee by ID              |
| `PUT`    | `/api/employees/<id>`     | Update employee by ID           |
| `DELETE` | `/api/employees/<id>`     | Delete employee by ID           |

### Attendance APIs

| Method   | Endpoint                       | Description                     |
|----------|--------------------------------|---------------------------------|
| `POST`   | `/api/attendance`              | Mark attendance (JSON body)     |
| `GET`    | `/api/attendance/<emp_id>`     | Get attendance records (supports `?from_date=`, `?to_date=`, `?month=`, `?status=`) |

### Report APIs

| Method   | Endpoint                       | Description                     |
|----------|--------------------------------|---------------------------------|
| `GET`    | `/api/reports/department`      | Department-wise statistics      |

### Example: Add Employee (POST /api/employees)

```json
{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+91 9876543210",
    "address": "HSR Layout, Bangalore",
    "designation": "Software Engineer",
    "department": "Engineering",
    "date_of_joining": "2024-01-15",
    "salary": 50000
}
```

### Example: Mark Attendance (POST /api/attendance)

```json
{
    "employee_id": 1,
    "date": "2024-01-15",
    "in_time": "09:00",
    "out_time": "18:00",
    "status": "Present"
}
```

---

## 📝 Coding Standards

- **PEP 8**: All Python code follows PEP 8 style guidelines
- **Docstrings**: Every function and class includes comprehensive docstrings
- **Type Safety**: Input validation on all API endpoints
- **Error Handling**: Proper try-catch blocks with meaningful error messages
- **RESTful Design**: Proper HTTP methods and status codes
- **Complexity Analysis**: Time and space complexity documented for all functions

---

## 📄 License

This project was developed as part of an internship assignment for **Kredily** (www.kredily.com).
