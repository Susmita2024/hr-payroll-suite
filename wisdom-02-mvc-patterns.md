# Wisdom 02 — MVC / MTV Patterns in Django

> Use this file when: deciding where code belongs, structuring a new feature end-to-end, or reviewing whether a layer is doing too much.

---

## Django's MTV = MVC

| MVC | Django | Responsibility |
|---|---|---|
| Model | Model | Data, constraints, DB queries |
| View | Template | Presentation — HTML, CSS, JS |
| Controller | View (+ URL) | Request handling, orchestration |

The naming is flipped from classical MVC, but the separation is the same.

---

## The Flow

```
Browser Request
    → urls.py          (routing — which view handles this?)
    → views.py         (controller — authenticate, call service, pick template)
    → services.py      (business logic — pure Python, no HTTP)
    → models.py        (data layer — ORM, queries)
    → templates/*.html (presentation — render context vars)
    → Response
```

Never skip layers. A template must not query the database. A model must not render HTML.

---

## URL Design

Keep URLs RESTful and predictable:

```python
# employees/urls.py
urlpatterns = [
    path('',                 EmployeeListView.as_view(),   name='employee-list'),
    path('<int:pk>/',        EmployeeDetailView.as_view(), name='employee-detail'),
    path('<int:pk>/edit/',   EmployeeUpdateView.as_view(), name='employee-update'),
    path('<int:pk>/delete/', EmployeeDeleteView.as_view(), name='employee-delete'),
    path('create/',          EmployeeCreateView.as_view(), name='employee-create'),
]
```

Use `name=` on every URL. Reference with `{% url 'employee-list' %}` in templates, never hardcode `/employees/`.

---

## View Layer Rules

- Use Django's **class-based generic views** for CRUD (ListView, DetailView, CreateView, UpdateView, DeleteView).
- Override only what you need (`get_queryset`, `get_context_data`, `form_valid`).
- Put authorization in `dispatch()` or use mixins — never inside `get()`/`post()`.
- Pass only what the template needs in `context` — no raw querysets if a list will do.

```python
class EmployeeListView(LoginRequiredMixin, ListView):
    model = Employee
    template_name = 'employee/list.html'
    context_object_name = 'employees'

    def get_queryset(self):
        return Employee.objects.filter(status='active').select_related('department', 'position')
```

---

## Model Layer Rules

- Fat models, thin views — business rules that relate only to one model belong on the model.
- Use `@property` for derived fields, not computed columns.
- Use `clean()` for model-level validation.
- Use `Meta.ordering` to set default sort order.

```python
class Employee(models.Model):
    ...
    @property
    def full_name(self):
        return self.user.get_full_name()

    def clean(self):
        if self.hire_date > date.today():
            raise ValidationError("Hire date cannot be in the future.")
```

---

## Template Layer Rules

- Templates display data only — no business decisions.
- Use template tags and filters for formatting, not Python logic in views.
- Break large templates into `{% include %}` partials.
- Keep `{% block %}` structure consistent: `base.html → layout.html → page.html`.

```
templates/
├── base.html          ← DOCTYPE, <head>, <body> shell
├── partials/
│   ├── _navbar.html
│   ├── _sidebar.html
│   └── _pagination.html
├── employee/
│   ├── list.html
│   ├── detail.html
│   └── form.html
```

---

## Services Layer (the missing Django layer)

Django doesn't generate this — you create it. Put it in `apps/<app>/services.py`.

```python
# apps/payroll/services.py
from decimal import Decimal

def process_payroll(period):
    employees = Employee.objects.filter(status='active')
    for emp in employees:
        gross = emp.position.base_salary
        deductions = gross * Decimal('0.12')
        Payslip.objects.update_or_create(
            employee=emp, period=period,
            defaults={'gross_pay': gross, 'deductions': deductions, 'net_pay': gross - deductions}
        )
```

Call services from views. Never call services from models or templates.
