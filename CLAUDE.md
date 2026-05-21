# HR Payroll Suite — Django Project

## Project Overview

A Django-based HR and Payroll management system. Handles employee records, attendance, leave management, salary processing, and payslip generation.

## Tech Stack

- **Backend**: Django 4.x / Django REST Framework
- **Database**: SQLite (development) → PostgreSQL (production)
- **Auth**: Django built-in auth + token/session auth
- **Python**: 3.11+

## Project Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run dev server
python manage.py runserver
```

## Django Apps (Planned Structure)

```
hrpayroll/          # Main Django project config
employees/          # Employee profiles, departments, positions
attendance/         # Daily attendance tracking
leave/              # Leave requests and approvals
payroll/            # Salary computation, payslips
accounts/           # Authentication, user roles
```

## Core Models

### employees
- `Department` — name, head
- `Position` — title, department, base_salary
- `Employee` — user, position, department, hire_date, status

### attendance
- `AttendanceRecord` — employee, date, time_in, time_out, status

### leave
- `LeaveType` — name, max_days_per_year
- `LeaveRequest` — employee, leave_type, start_date, end_date, status, approved_by

### payroll
- `PayrollPeriod` — month, year, status
- `Payslip` — employee, period, gross_pay, deductions, net_pay

## Common Commands

```bash
python manage.py startapp <appname>
python manage.py makemigrations
python manage.py migrate
python manage.py shell
python manage.py test
```

## URL Structure

```
/admin/                     # Django admin
/api/employees/             # Employee CRUD
/api/attendance/            # Attendance logs
/api/leave/                 # Leave requests
/api/payroll/               # Payslip generation
/api/auth/                  # Login / logout / token
```

## Key Conventions

- Use class-based views (APIView or ModelViewSet via DRF)
- Serializers live in `<app>/serializers.py`
- Business logic in `<app>/services.py`, not views
- Use `django.contrib.auth.models.User` with a `OneToOneField` Employee profile
- All money fields: `DecimalField(max_digits=10, decimal_places=2)`
- Date fields: use `DateField`, never store as strings

## Environment Variables

Store secrets in `.env` (never commit it):

```
SECRET_KEY=...
DEBUG=True
DATABASE_URL=...
```

Use `python-decouple` or `django-environ` to load them.

## Testing

```bash
python manage.py test                  # all tests
python manage.py test employees        # single app
python manage.py test --verbosity=2    # verbose
```

Write tests in `<app>/tests.py` using `django.test.TestCase`.

## Notes

- Run `makemigrations` after every model change
- Admin registration goes in `<app>/admin.py`
- Keep views thin — put computation logic in services or model methods
