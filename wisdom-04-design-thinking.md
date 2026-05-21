# Wisdom 04 — Design Thinking for Features

> Use this file when: starting a new feature, designing a form/flow, or deciding what a page/endpoint should do before writing code.

---

## The 5 Stages (Applied to Engineering)

| Stage | Question to answer before coding |
|---|---|
| Empathize | Who uses this? What's their goal? What do they already know? |
| Define | What is the exact problem this feature solves? (One sentence.) |
| Ideate | What are 2–3 ways to solve it? Pick the simplest that meets the need. |
| Prototype | Sketch the form/page layout before writing HTML. |
| Test | Does it work end-to-end? Does it handle the edge case? |

Never skip Define. "Add a payroll screen" is not a definition. "An HR manager needs to trigger monthly payroll processing for all active employees and see per-employee results" is.

---

## Feature Definition Template

Before writing a single line of code for a feature, write this down (in a comment, Notion, or a ticket):

```
WHO:    HR Manager
GOAL:   Process monthly payroll for all active employees
ACTION: Click "Run Payroll" → system computes payslips → shows summary table
EDGE:   What if an employee has no position/salary set?
EDGE:   What if payroll for this period was already processed?
OUT:    A list of Payslip records and a success/error message
```

---

## URL → View → Template Thinking

Design top-down. Start from the user action, not the model:

1. **What URL does the user navigate to?** → `GET /payroll/run/`
2. **What do they see?** → Period selector + active employee count + "Run" button
3. **What happens on submit?** → `POST /payroll/run/` → service → redirect to results
4. **What do the results look like?** → Table: employee name, gross, deductions, net

Only after this design do you write `urls.py → views.py → services.py → template`.

---

## Form Design Principles

- Show only fields the user needs for **this action** — not all model fields.
- Group related fields visually with `<fieldset>`.
- Inline validation errors next to the field, not just at the top.
- Destructive actions (delete, process payroll) require a confirmation step.
- Disable the submit button after click to prevent double-submit.

```html
<form method="post" id="payroll-form">
  {% csrf_token %}
  <fieldset>
    <legend>Select Period</legend>
    {{ form.month }} {{ form.year }}
  </fieldset>
  {% if form.errors %}
    <div class="alert alert--error">{{ form.non_field_errors }}</div>
  {% endif %}
  <button type="submit" data-disable-on-submit>Run Payroll</button>
</form>
```

---

## Progressive Disclosure

Don't overwhelm with options. Show the minimum needed, reveal more on demand.

- Employee list: show name, department, status. Link to detail for everything else.
- Payslip list: show period, net pay, status. Link to view breakdown.
- Filters: hide advanced filters behind "Show filters" toggle.

---

## Feedback Loops

Every user action needs immediate feedback:

| Action | Feedback |
|---|---|
| Form submit success | Django messages → `{% include 'components/alert.html' %}` |
| Form validation error | Field-level error below each input |
| Delete confirmation | Modal: "Are you sure? This cannot be undone." |
| Long operation (payroll) | Button state change + spinner + result page |
| Empty state | "No employees found. Add one." — never a blank page. |

---

## Accessibility Basics

- All form inputs have a `<label for="...">`.
- Error messages are linked to inputs with `aria-describedby`.
- Color is never the only indicator (use icons + text alongside color).
- Tab order follows visual order.
- Buttons that do destructive things say what they do: "Delete Employee", not just "Delete".
