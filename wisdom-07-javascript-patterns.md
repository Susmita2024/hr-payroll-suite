# Wisdom 07 — JavaScript Patterns for Django Template Projects

> Use this file when: writing any JS for the project — event handlers, fetch calls, DOM manipulation, or progressive enhancement.

---

## Philosophy: Progressive Enhancement

The page must work without JavaScript. JS adds polish — confirmation modals, inline validation, dynamic filters, auto-save. It does not replace server-side logic.

- Forms submit to Django views via `POST` by default.
- JS intercepts only when it improves UX (no full reload needed, spinner feedback, etc.).
- If JS fails to load, the user can still use the app.

---

## Module Structure

Use native ES modules (`type="module"`). No bundler needed for a Django project of this scale.

```
static/js/
├── main.js           ← DOMContentLoaded, import and init all components
├── utils/
│   ├── csrf.js       ← getCsrfToken()
│   ├── fetch.js      ← jsonFetch() wrapper
│   └── dom.js        ← $(), $$(), on() helpers
├── components/
│   ├── modal.js
│   ├── data-table.js ← sorting, inline search
│   ├── alert.js      ← auto-dismiss
│   └── confirm.js    ← delete confirmation
└── pages/            ← page-specific scripts (rare)
```

---

## CSRF Token Utility

Django requires the CSRF token on all non-GET fetch requests.

```js
// static/js/utils/csrf.js
export function getCsrfToken() {
  return document.cookie
    .split('; ')
    .find(row => row.startsWith('csrftoken='))
    ?.split('=')[1] ?? '';
}
```

---

## Fetch Wrapper

```js
// static/js/utils/fetch.js
import { getCsrfToken } from './csrf.js';

export async function jsonFetch(url, { method = 'GET', data = null } = {}) {
  const options = {
    method,
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCsrfToken(),
    },
  };
  if (data) options.body = JSON.stringify(data);

  const response = await fetch(url, options);
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw Object.assign(new Error(err.detail ?? 'Request failed'), { status: response.status, data: err });
  }
  return response.json();
}
```

Usage:
```js
import { jsonFetch } from '../utils/fetch.js';

try {
  const result = await jsonFetch('/api/payroll/periods/', { method: 'POST', data: { month: 5, year: 2026 } });
  // handle success
} catch (err) {
  // handle error — show alert
}
```

---

## DOM Helpers

Avoid repeating `document.querySelector` everywhere.

```js
// static/js/utils/dom.js
export const $ = (sel, ctx = document) => ctx.querySelector(sel);
export const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];
export const on = (el, event, handler, opts) => el?.addEventListener(event, handler, opts);
```

---

## Modal Component

```js
// static/js/components/modal.js
import { $, on } from '../utils/dom.js';

export function initModals() {
  // Open
  $$('[data-modal-target]').forEach(trigger => {
    on(trigger, 'click', () => {
      const modal = $(`#${trigger.dataset.modalTarget}`);
      modal?.classList.add('modal--open');
      modal?.querySelector('[autofocus]')?.focus();
    });
  });

  // Close via button
  $$('[data-modal-close]').forEach(btn => {
    on(btn, 'click', () => btn.closest('.modal')?.classList.remove('modal--open'));
  });

  // Close on backdrop click
  $$('.modal').forEach(modal => {
    on(modal, 'click', e => {
      if (e.target === modal) modal.classList.remove('modal--open');
    });
  });

  // Close on Escape
  on(document, 'keydown', e => {
    if (e.key === 'Escape') $$('.modal--open').forEach(m => m.classList.remove('modal--open'));
  });
}
```

---

## Alert Auto-Dismiss

```js
// static/js/components/alert.js
export function initAlerts() {
  $$('.alert').forEach(alert => {
    // Auto-dismiss success/info after 4s
    if (alert.classList.contains('alert--success') || alert.classList.contains('alert--info')) {
      setTimeout(() => alert.remove(), 4000);
    }

    // Manual close button
    const closeBtn = alert.querySelector('.alert__close');
    on(closeBtn, 'click', () => alert.remove());
  });
}
```

---

## Disable Submit on Click (prevent double-submit)

```js
// static/js/main.js (add to DOMContentLoaded)
$$('form').forEach(form => {
  on(form, 'submit', () => {
    form.querySelectorAll('[type="submit"]').forEach(btn => {
      btn.disabled = true;
      btn.textContent = 'Processing...';
    });
  });
});
```

---

## main.js Bootstrap

```js
// static/js/main.js
import { initModals } from './components/modal.js';
import { initAlerts } from './components/alert.js';

document.addEventListener('DOMContentLoaded', () => {
  initModals();
  initAlerts();
});
```

---

## Rules

- **No inline JS** — `onclick="..."` in HTML is forbidden.
- **Event delegation** where possible — attach one listener to a parent, not 50 to children.
- **No global variables** — everything in modules.
- **Null-check DOM nodes** — `el?.addEventListener(...)` — templates may conditionally render elements.
- **No direct DOM manipulation for business logic** — that belongs in the Django view.
