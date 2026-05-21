# HR Payroll Suite — Django Project

## Project Overview

A Django template-based HR and Payroll management system. Handles employee records, attendance, leave management, salary processing, and payslip generation. Frontend is Django templates + vanilla JS + BEM CSS (no React/Vue).

## Tech Stack

- **Backend**: Django 4.x + Django REST Framework
- **Frontend**: Django Templates, Vanilla JS (ES modules), BEM CSS
- **Database**: SQLite (development) → PostgreSQL (production)
- **Auth**: Django built-in session auth
- **Python**: 3.12+

---

## Wisdom Files — Read Before You Code

Each wisdom file covers a specific engineering concern. **Read the relevant file before starting a task**, so you don't have to re-derive patterns from scratch each time.

| File | Read When |
|---|---|
| [wisdom-01-solid-principles.md](wisdom-01-solid-principles.md) | Designing models, services, views, or any class that will grow |
| [wisdom-02-mvc-patterns.md](wisdom-02-mvc-patterns.md) | Deciding where code belongs; structuring a new feature end-to-end |
| [wisdom-03-component-structuring.md](wisdom-03-component-structuring.md) | Creating or refactoring templates, organizing static assets |
| [wisdom-04-design-thinking.md](wisdom-04-design-thinking.md) | Starting a new feature; designing a form or user flow |
| [wisdom-05-html-patterns.md](wisdom-05-html-patterns.md) | Writing or reviewing any template; building data tables or forms |
| [wisdom-06-css-architecture.md](wisdom-06-css-architecture.md) | Writing CSS; naming classes; theming; responsive layout |
| [wisdom-07-javascript-patterns.md](wisdom-07-javascript-patterns.md) | Writing any JS — modals, fetch, event handlers, progressive enhancement |
| [wisdom-08-pragmatic-engineering.md](wisdom-08-pragmatic-engineering.md) | Making architecture decisions; reviewing your own code before committing |
| [wisdom-09-django-template-patterns.md](wisdom-09-django-template-patterns.md) | Template inheritance; template tags; context processors; pagination |
| [wisdom-10-forms-and-validation.md](wisdom-10-forms-and-validation.md) | Building any form — ModelForm, workflow forms, validation layers |

### Task → Wisdom File Mapping

| Task type | Wisdom files to read |
|---|---|
| New Django app / model | 01 (SOLID), 02 (MVC), 08 (pragmatic) |
| New page / view | 02 (MVC), 04 (design thinking), 09 (template patterns) |
| New template | 03 (components), 05 (HTML), 09 (template patterns) |
| New form | 04 (design thinking), 05 (HTML), 10 (forms & validation) |
| New CSS component | 03 (component structuring), 06 (CSS architecture) |
| New JS interaction | 07 (JS patterns) |
| Refactoring code | 01 (SOLID), 08 (pragmatic) |
| Full feature (end-to-end) | 01 + 02 + 04 + 05 + 06 + 07 + 10 |

### When to Update a Wisdom File

Update the relevant wisdom file when:
- A new pattern is established that differs from what's documented (e.g., a new CSS naming convention is agreed upon).
- A documented approach is found to cause bugs or friction (replace the bad example).
- A new task type appears that is not covered by any existing wisdom file.
- A convention is changed project-wide (e.g., switching from BEM to another methodology).

When a new kind of task arises with no matching wisdom file, **create a new `wisdom-NN-<topic>.md`** in the root, then add it to the table above.

---

## Project Structure

```
HR-payroll-suite/
├── config/                  # Django project config
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   └── development.py   # Dev-only overrides
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── employee/            # Department, Position, Employee models
│   ├── leave/               # LeaveType, LeaveRequest models
│   └── payroll/             # PayrollPeriod, Payslip models
├── static/
│   ├── css/
│   │   ├── base.css         # Design tokens, reset, typography
│   │   ├── layout.css       # App shell grid
│   │   └── components/      # One CSS file per component
│   ├── js/
│   │   ├── main.js          # Entry point — imports and inits components
│   │   ├── utils/           # csrf.js, fetch.js, dom.js
│   │   └── components/      # modal.js, alert.js, data-table.js
│   └── images/
├── templates/
│   ├── base.html
│   ├── layouts/
│   │   └── dashboard.html
│   ├── partials/            # _navbar.html, _sidebar.html, _messages.html
│   ├── components/          # Reusable template components
│   └── <app>/               # Per-app templates: list.html, detail.html, form.html
├── media/
├── manage.py
├── requirements.txt
├── README.md
└── wisdom-*.md              # Engineering wisdom files (read before coding)
```

---

## Django Apps

Each app follows the same internal structure:

```
apps/<app>/
├── __init__.py
├── apps.py
├── models.py       ← Data shape, constraints, get_absolute_url()
├── services.py     ← Business logic (create this file when needed)
├── forms.py        ← ModelForms and workflow forms (create when needed)
├── serializers.py  ← DRF serializers for API endpoints
├── views.py        ← Class-based views (thin — delegate to services)
├── urls.py         ← URL patterns with name= on every route
├── admin.py        ← Admin registration
├── tests.py        ← TestCase classes
└── migrations/
```

---

## Key Conventions

- **Views are thin** — max ~15 lines per method; business logic lives in `services.py`.
- **Templates display only** — no DB queries in templates; pass everything via context.
- **BEM CSS naming** — `.block__element--modifier`; use CSS custom properties for all values.
- **ES modules** — no inline JS; all JS in `static/js/` as modules loaded via `type="module"`.
- **Money fields** — always `DecimalField(max_digits=10, decimal_places=2)`.
- **Date fields** — always `DateField`; never store dates as strings.
- **URL names** — every `path()` has `name=`; templates use `{% url 'name' %}`.
- **CSRF** — `{% csrf_token %}` in every `<form method="post">`.
- **`select_related`** — always use on querysets that access FK/O2O in templates.

---

## Common Commands

```bash
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py test
python manage.py collectstatic
python manage.py shell
```

---

## URL Structure

```
/admin/
/employees/               employee-list
/employees/<pk>/          employee-detail
/employees/create/        employee-create
/employees/<pk>/edit/     employee-update
/employees/<pk>/delete/   employee-delete
/leave/requests/          leave-request-list
/leave/requests/create/   leave-request-create
/payroll/run/             payroll-run
/payroll/payslips/        payslip-list
/api/employees/           REST API
/api/leave/               REST API
/api/payroll/             REST API
```

---

## Environment Variables

Store in `.env` (never commit):

```
SECRET_KEY=...
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
```

Load with `python-decouple`:
```python
from decouple import config
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
```

---

## Testing

```bash
python manage.py test                    # all apps
python manage.py test apps.employee      # single app
python manage.py test --verbosity=2      # verbose output
```

Write tests in `apps/<app>/tests.py` using `django.test.TestCase` and `django.test.Client`.

---

## Git Workflow

- Branch per ticket: `feature/02-employee-models`, `fix/payslip-rounding`
- Commit format: `feat:`, `fix:`, `refactor:`, `style:`, `test:`, `docs:`
- Never commit: `.env`, `db.sqlite3`, `__pycache__/`, `/media/` uploads, `/staticfiles/`

Follow notion link and work on the given instructions. Make sure you are experienced software engineer, and have good fundamental knowledge of ux and ui. Just don't divert focus on anything else rather than making clean and simple design to finish the complexity. Use design psychology and eye pattern matching in consistent way.