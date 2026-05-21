# HR Payroll Suite

A Django REST API for HR and Payroll management, covering employee records, leave management, and payroll processing.

## Requirements

- Python 3.11+
- pip

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository-url>
cd HR-payroll-suite
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create a superuser

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

## Project Structure

```
HR-payroll-suite/
├── config/                  # Django project configuration
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   └── development.py   # Dev overrides
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── employee/            # Employee, Department, Position models
│   ├── leave/               # Leave types and requests
│   └── payroll/             # Payroll periods and payslips
├── static/                  # Static files
├── media/                   # User-uploaded files
├── templates/               # HTML templates
├── manage.py
└── requirements.txt
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `/admin/` | Django admin panel |
| `/api/employees/` | Employee CRUD |
| `/api/employees/departments/` | Department CRUD |
| `/api/employees/positions/` | Position CRUD |
| `/api/leave/types/` | Leave type management |
| `/api/leave/requests/` | Leave request management |
| `/api/payroll/periods/` | Payroll period management |
| `/api/payroll/payslips/` | Payslip management |

## Running Tests

```bash
python manage.py test
```

## Team Members

- Add team members here
