# Wisdom 10 — Forms, Validation & UX Patterns

> Use this file when: building any form — employee creation, leave requests, payroll processing, login — or designing the validation logic behind it.

---

## Form Layer Choices

| Scenario | Use |
|---|---|
| Simple model CRUD | `ModelForm` |
| Cross-model or workflow form | Plain `Form` |
| API input validation | DRF `Serializer` |
| Search / filter form | Plain `Form` with no `save()` |

Never validate in views. All validation belongs in the form or serializer.

---

## ModelForm Best Practice

```python
# apps/employee/forms.py
from django import forms
from .models import Employee

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['employee_id', 'department', 'position', 'hire_date', 'phone', 'address']
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_employee_id(self):
        eid = self.cleaned_data['employee_id'].strip().upper()
        qs = Employee.objects.filter(employee_id=eid)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This employee ID is already taken.")
        return eid

    def clean(self):
        cleaned = super().clean()
        # Cross-field validation goes here
        return cleaned
```

---

## View + Form Pattern (CreateView / UpdateView)

Use Django's generic views — they handle `GET` (empty/prepopulated form) and `POST` (validate + save) automatically.

```python
# apps/employee/views.py
from django.views.generic.edit import CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages

class EmployeeCreateView(LoginRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'employee/form.html'
    success_url = reverse_lazy('employee-list')

    def form_valid(self, form):
        messages.success(self.request, "Employee created successfully.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the errors below.")
        return super().form_invalid(form)
```

---

## Non-Model Workflow Form

For actions like "Run Payroll" that aren't directly saving a model:

```python
# apps/payroll/forms.py
from django import forms

MONTH_CHOICES = [(i, i) for i in range(1, 13)]

class RunPayrollForm(forms.Form):
    month = forms.ChoiceField(choices=MONTH_CHOICES)
    year  = forms.IntegerField(min_value=2020, max_value=2030)

    def clean(self):
        cleaned = super().clean()
        from .models import PayrollPeriod
        if PayrollPeriod.objects.filter(
            month=cleaned.get('month'), year=cleaned.get('year'), status='processed'
        ).exists():
            raise forms.ValidationError("Payroll for this period has already been processed.")
        return cleaned
```

---

## Form Template Pattern

```html
{# employee/form.html #}
{% extends 'layouts/dashboard.html' %}
{% block page_content %}
<div class="page-header">
  <h1>{% if form.instance.pk %}Edit{% else %}Add{% endif %} Employee</h1>
</div>

<form method="post" class="form" novalidate>
  {% csrf_token %}

  {% if form.non_field_errors %}
    <div role="alert" class="alert alert--error">
      {% for error in form.non_field_errors %}{{ error }}{% endfor %}
    </div>
  {% endif %}

  {% for field in form %}
    <div class="form-group {% if field.errors %}form-group--error{% endif %}">
      <label for="{{ field.id_for_label }}" class="form-label">
        {{ field.label }}{% if field.field.required %} <span aria-hidden="true">*</span>{% endif %}
      </label>
      {{ field }}
      {% if field.help_text %}
        <p class="form-help">{{ field.help_text }}</p>
      {% endif %}
      {% for error in field.errors %}
        <p class="form-error" id="{{ field.id_for_label }}-error">{{ error }}</p>
      {% endfor %}
    </div>
  {% endfor %}

  <div class="form-actions">
    <button type="submit" class="btn btn--primary">
      {% if form.instance.pk %}Save Changes{% else %}Create{% endif %}
    </button>
    <a href="{% url 'employee-list' %}" class="btn btn--ghost">Cancel</a>
  </div>
</form>
{% endblock %}
```

---

## CSS for Forms

```css
/* static/css/components/form.css */
.form-group { display: flex; flex-direction: column; gap: var(--space-1); margin-bottom: var(--space-4); }
.form-label { font-size: var(--text-sm); font-weight: 500; color: var(--color-text); }
.form-group input,
.form-group select,
.form-group textarea {
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  font-size: var(--text-base);
  width: 100%;
}
.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(37,99,235,.15);
}
.form-group--error input,
.form-group--error select,
.form-group--error textarea { border-color: var(--color-danger); }
.form-error { font-size: var(--text-sm); color: var(--color-danger); }
.form-help  { font-size: var(--text-sm); color: var(--color-text-muted); }
.form-actions { display: flex; gap: var(--space-3); margin-top: var(--space-6); }
```

---

## Validation Layers (Defense in Depth)

| Layer | Tool | Validates |
|---|---|---|
| HTML | `required`, `type`, `min/max` | Basic client-side (skippable by user) |
| Django Form | `clean_<field>()`, `clean()` | Business rules, cross-field, DB uniqueness |
| Model | `clean()`, field constraints | Data integrity |
| Database | `unique=True`, `NOT NULL` | Last line of defense |

Never rely on only one layer. HTML validation is UX only, not security.
