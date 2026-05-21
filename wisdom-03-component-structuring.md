# Wisdom 03 — Component Structuring

> Use this file when: creating or refactoring templates, deciding how to split a UI feature, or organizing static assets.

---

## What Is a Component Here?

In a Django template project (no React/Vue), a component is a **self-contained unit** of HTML + scoped CSS + optional JS that can be reused via `{% include %}`.

```
templates/components/
├── card.html
├── badge.html
├── alert.html
├── pagination.html
├── modal.html
└── data-table.html

static/css/components/
├── card.css
├── badge.css
├── alert.css
└── data-table.css

static/js/components/
├── modal.js
└── data-table.js
```

---

## Component Contract

Every component should:

1. **Accept context variables** — not hardcode text or URLs inside the partial.
2. **Be self-contained** — its CSS is in its own file, not scattered in page CSS.
3. **Declare what it needs** — comment the expected variables at the top of the template.

```html
{# components/card.html #}
{# Required: title (str), body (str) #}
{# Optional: footer_url (str), badge_text (str), badge_color (str) #}

<div class="card">
  <div class="card__header">
    <h3 class="card__title">{{ title }}</h3>
    {% if badge_text %}
      {% include 'components/badge.html' with text=badge_text color=badge_color %}
    {% endif %}
  </div>
  <div class="card__body">{{ body }}</div>
  {% if footer_url %}
    <div class="card__footer">
      <a href="{{ footer_url }}">View details</a>
    </div>
  {% endif %}
</div>
```

Usage:
```html
{% include 'components/card.html' with title="John Doe" body="Senior Engineer" footer_url=emp.get_absolute_url %}
```

---

## Page vs Layout vs Component

| Type | Purpose | Example |
|---|---|---|
| Layout | Shell + slots | `base.html`, `dashboard_layout.html` |
| Page | One route's content | `employee/list.html` |
| Component | Reusable chunk | `components/card.html` |
| Partial | Non-reusable page section | `employee/_filters.html` |

Prefix non-reusable partials with `_` to signal they're not standalone.

---

## Composition Over Nesting

Prefer composing small components over building one large template.

**Avoid:**
```html
<!-- employee/list.html — 300 lines of mixed concerns -->
```

**Prefer:**
```html
<!-- employee/list.html -->
{% extends 'layouts/dashboard.html' %}
{% block content %}
  {% include 'employee/_filters.html' %}
  {% include 'components/data-table.html' with rows=employees columns=columns %}
  {% include 'components/pagination.html' with page_obj=page_obj %}
{% endblock %}
```

---

## Static Asset Organization

```
static/
├── css/
│   ├── base.css          ← reset, custom properties, typography
│   ├── layout.css        ← grid, sidebar, navbar
│   ├── components/       ← one file per component
│   └── pages/            ← page-specific overrides (use sparingly)
├── js/
│   ├── main.js           ← global init, event delegation
│   ├── components/       ← component scripts
│   └── utils/            ← shared helpers (formatDate, fetchJSON, etc.)
└── images/
```

Load order in `base.html`:
1. `base.css`
2. `layout.css`
3. Component CSS files (via `{% block extra_css %}`)
4. Page-specific CSS last

---

## JS Component Pattern (Vanilla)

No framework — use the **init function pattern**:

```js
// static/js/components/modal.js
function initModal(triggerId, modalId) {
  const trigger = document.getElementById(triggerId);
  const modal = document.getElementById(modalId);
  if (!trigger || !modal) return;

  trigger.addEventListener('click', () => modal.classList.add('modal--open'));
  modal.querySelector('[data-close]').addEventListener('click', () =>
    modal.classList.remove('modal--open')
  );
}

export { initModal };
```

```js
// static/js/main.js
import { initModal } from './components/modal.js';
document.addEventListener('DOMContentLoaded', () => {
  initModal('btn-delete', 'modal-confirm-delete');
});
```

This keeps components testable, avoids global state, and lets you mount/unmount cleanly.
