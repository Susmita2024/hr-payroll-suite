# Wisdom 09 — Django Template Patterns

> Use this file when: writing Django templates, template tags, context processors, or deciding how to pass data from views to templates.

---

## Template Inheritance Chain

```
base.html               ← DOCTYPE, head, body shell, global CSS/JS
  └── layouts/dashboard.html  ← sidebar + main layout, auth check
        └── employee/list.html ← actual page content
```

```html
{# layouts/dashboard.html #}
{% extends 'base.html' %}
{% block body_class %}layout--dashboard{% endblock %}
{% block content %}
<div class="layout">
  {% include 'partials/_sidebar.html' %}
  <main class="layout__main">
    {% include 'partials/_messages.html' %}
    <div class="page-content">
      {% block page_content %}{% endblock %}
    </div>
  </main>
</div>
{% endblock %}
```

```html
{# employee/list.html #}
{% extends 'layouts/dashboard.html' %}
{% block title %}Employees — HR Suite{% endblock %}
{% block page_content %}
  <h1 class="page-title">Employees</h1>
  ...
{% endblock %}
```

---

## Context Data Rules

Pass only what the template needs. Name context keys clearly.

```python
# Good
def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    ctx['departments'] = Department.objects.all()
    ctx['active_count'] = Employee.objects.filter(status='active').count()
    return ctx
```

- Use `context_object_name` on generic views instead of the default `object_list`.
- Avoid passing raw querysets when a plain list suffices — querysets evaluate lazily in templates, which hides N+1 bugs.
- Never compute values inside templates with template tags when a view or service can do it.

---

## Template Tags vs Filters

| Use | Tool |
|---|---|
| Format a value for display | Filter |
| Render a reusable UI chunk with logic | Inclusion tag |
| Compute a value and assign it | Simple tag with `as` |
| Conditionals / loops | Built-in `{% if %}` / `{% for %}` |

```python
# apps/employee/templatetags/employee_tags.py
from django import template
from apps.employee.models import Employee

register = template.Library()

@register.filter
def status_label(status):
    return {'active': 'Active', 'inactive': 'Inactive', 'terminated': 'Terminated'}.get(status, status)

@register.inclusion_tag('components/employee_card.html')
def employee_card(employee):
    return {'employee': employee}

@register.simple_tag
def active_employee_count():
    return Employee.objects.filter(status='active').count()
```

Load in template:
```html
{% load employee_tags %}
{{ employee.status|status_label }}
{% employee_card employee %}
{% active_employee_count as count %}
<p>{{ count }} active employees</p>
```

---

## URL Reversing

Always use `{% url %}` — never hardcode paths.

```html
<a href="{% url 'employee-detail' pk=employee.pk %}">View</a>
<a href="{% url 'employee-update' pk=employee.pk %}">Edit</a>
<form action="{% url 'employee-delete' pk=employee.pk %}" method="post">
```

Add `get_absolute_url()` to models so templates and redirects share one source:

```python
class Employee(models.Model):
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('employee-detail', kwargs={'pk': self.pk})
```

Then in templates: `<a href="{{ employee.get_absolute_url }}">View</a>`

---

## Pagination

```python
# views.py
class EmployeeListView(LoginRequiredMixin, ListView):
    model = Employee
    paginate_by = 25
    template_name = 'employee/list.html'
    context_object_name = 'employees'
```

```html
{# components/pagination.html #}
{% if page_obj.has_other_pages %}
<nav class="pagination" aria-label="Pagination">
  {% if page_obj.has_previous %}
    <a class="pagination__link" href="?page={{ page_obj.previous_page_number }}">Previous</a>
  {% endif %}
  <span class="pagination__info">
    Page {{ page_obj.number }} of {{ page_obj.paginator.num_pages }}
  </span>
  {% if page_obj.has_next %}
    <a class="pagination__link" href="?page={{ page_obj.next_page_number }}">Next</a>
  {% endif %}
</nav>
{% endif %}
```

---

## Context Processors (Global Template Variables)

For data needed on every page (current user's employee profile, unread notifications count):

```python
# config/context_processors.py
def hr_globals(request):
    if not request.user.is_authenticated:
        return {}
    try:
        profile = request.user.employee_profile
    except Exception:
        profile = None
    return {'current_employee': profile}
```

Register in `settings/base.py`:
```python
TEMPLATES[0]['OPTIONS']['context_processors'].append('config.context_processors.hr_globals')
```

---

## Static Files in Templates

```html
{% load static %}
<img src="{% static 'images/logo.svg' %}" alt="HR Suite">
<link rel="stylesheet" href="{% static 'css/components/data-table.css' %}">
```

In production, run `python manage.py collectstatic` before deploying.

---

## Security Rules in Templates

- Always use `{{ value }}` — Django auto-escapes HTML.
- Use `{{ value|safe }}` ONLY if the value comes from a trusted source (your own code, not user input).
- Never render user-submitted content with `|safe`.
- `{% csrf_token %}` in every `<form method="post">`.
