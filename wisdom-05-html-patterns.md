# Wisdom 05 — HTML Patterns for Django Templates

> Use this file when: writing or reviewing templates, structuring forms, or deciding which HTML elements to use.

---

## Base Template Shell

Every page inherits from `base.html`. Keep it minimal — just structure, no content.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}HR Payroll Suite{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'css/base.css' %}">
  <link rel="stylesheet" href="{% static 'css/layout.css' %}">
  {% block extra_css %}{% endblock %}
</head>
<body class="{% block body_class %}{% endblock %}">
  {% include 'partials/_navbar.html' %}
  <div class="layout">
    {% include 'partials/_sidebar.html' %}
    <main class="layout__main">
      {% include 'partials/_messages.html' %}
      {% block content %}{% endblock %}
    </main>
  </div>
  <script src="{% static 'js/main.js' %}" type="module"></script>
  {% block extra_js %}{% endblock %}
</body>
</html>
```

---

## Semantic Element Choices

| Purpose | Element |
|---|---|
| Page title | `<h1>` (one per page) |
| Section headings | `<h2>`, `<h3>` in order |
| Navigation links | `<nav>` + `<ul>` + `<li>` + `<a>` |
| Data table | `<table>` + `<thead>` + `<tbody>` + `<th scope="col">` |
| Form | `<form>` + `<fieldset>` + `<label>` + `<input>` |
| Action button | `<button type="submit">` or `<button type="button">` |
| Link | `<a href="...">` — never `<div onclick>` |
| Status badge | `<span class="badge badge--active">Active</span>` |
| Alert/notification | `<div role="alert" class="alert">` |

---

## Django Form Rendering

Never dump `{{ form.as_p }}` in production templates. Render field-by-field for control.

```html
<form method="post" novalidate>
  {% csrf_token %}

  <div class="form-group {% if form.first_name.errors %}form-group--error{% endif %}">
    <label for="{{ form.first_name.id_for_label }}">First Name</label>
    {{ form.first_name }}
    {% for error in form.first_name.errors %}
      <span class="form-error">{{ error }}</span>
    {% endfor %}
  </div>

  <div class="form-actions">
    <button type="submit" class="btn btn--primary">Save</button>
    <a href="{% url 'employee-list' %}" class="btn btn--ghost">Cancel</a>
  </div>
</form>
```

---

## Data Tables

```html
<table class="data-table">
  <thead>
    <tr>
      <th scope="col">Employee</th>
      <th scope="col">Department</th>
      <th scope="col">Status</th>
      <th scope="col"><span class="sr-only">Actions</span></th>
    </tr>
  </thead>
  <tbody>
    {% for emp in employees %}
    <tr>
      <td>{{ emp.full_name }}</td>
      <td>{{ emp.department.name }}</td>
      <td>
        <span class="badge badge--{{ emp.status }}">{{ emp.get_status_display }}</span>
      </td>
      <td class="data-table__actions">
        <a href="{% url 'employee-detail' emp.pk %}">View</a>
        <a href="{% url 'employee-update' emp.pk %}">Edit</a>
      </td>
    </tr>
    {% empty %}
    <tr>
      <td colspan="4" class="data-table__empty">No employees found.</td>
    </tr>
    {% endfor %}
  </tbody>
</table>
```

---

## Delete Confirmation Pattern

```html
<!-- Trigger -->
<button type="button" class="btn btn--danger"
        data-modal-target="modal-delete-{{ emp.pk }}">
  Delete
</button>

<!-- Modal -->
<div id="modal-delete-{{ emp.pk }}" class="modal" role="dialog"
     aria-labelledby="modal-title-{{ emp.pk }}" aria-modal="true">
  <div class="modal__box">
    <h2 id="modal-title-{{ emp.pk }}">Delete {{ emp.full_name }}?</h2>
    <p>This action cannot be undone.</p>
    <form method="post" action="{% url 'employee-delete' emp.pk %}">
      {% csrf_token %}
      <button type="submit" class="btn btn--danger">Yes, Delete</button>
      <button type="button" class="btn btn--ghost" data-modal-close>Cancel</button>
    </form>
  </div>
</div>
```

---

## Django Messages Partial

```html
{# partials/_messages.html #}
{% for message in messages %}
  <div role="alert" class="alert alert--{{ message.tags }}">
    {{ message }}
    <button type="button" class="alert__close" aria-label="Close">&times;</button>
  </div>
{% endfor %}
```

Map Django message levels to CSS classes in `settings/base.py`:
```python
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG:   'debug',
    messages.INFO:    'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR:   'error',
}
```

---

## Accessibility Checklist per Template

- [ ] Every `<img>` has `alt` text (or `alt=""` if decorative)
- [ ] Every form `<input>` has a linked `<label>`
- [ ] Errors are `role="alert"` or linked via `aria-describedby`
- [ ] Interactive elements reachable by keyboard (tab order)
- [ ] Page `<title>` is meaningful and unique per page
- [ ] `<h1>` exists and is unique per page
