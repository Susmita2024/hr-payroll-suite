# Wisdom 06 — CSS Architecture

> Use this file when: writing or refactoring CSS, naming classes, adding themes, or deciding how to style a new component.

---

## Methodology: BEM + Custom Properties

Use **BEM** (Block Element Modifier) for class naming. Use **CSS custom properties** for all design tokens.

### BEM Structure

```
.block {}              ← independent component
.block__element {}     ← child inside the block
.block--modifier {}    ← variation of the block or element
```

**Examples:**
```css
.card {}
.card__header {}
.card__body {}
.card__footer {}
.card--highlighted {}

.btn {}
.btn--primary {}
.btn--danger {}
.btn--ghost {}
.btn--sm {}

.badge {}
.badge--active {}
.badge--inactive {}
.badge--pending {}
```

No nesting beyond two levels. `.card__header__icon` is wrong — make `.card__icon` instead.

---

## Design Tokens (Custom Properties)

All values that repeat — colors, spacing, typography — go in `:root` in `base.css`. Never hardcode hex or px values in component files.

```css
/* static/css/base.css */
:root {
  /* Colors */
  --color-primary:       #2563eb;
  --color-primary-hover: #1d4ed8;
  --color-danger:        #dc2626;
  --color-success:       #16a34a;
  --color-warning:       #ca8a04;
  --color-info:          #0891b2;

  --color-text:          #111827;
  --color-text-muted:    #6b7280;
  --color-border:        #e5e7eb;
  --color-bg:            #f9fafb;
  --color-surface:       #ffffff;

  /* Spacing (4px base) */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  --space-12: 3rem;

  /* Typography */
  --font-sans: 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --text-sm:   0.875rem;
  --text-base: 1rem;
  --text-lg:   1.125rem;
  --text-xl:   1.25rem;
  --text-2xl:  1.5rem;

  /* Borders */
  --radius-sm: 0.25rem;
  --radius:    0.375rem;
  --radius-lg: 0.5rem;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0,0,0,.05);
  --shadow:    0 1px 3px rgba(0,0,0,.1), 0 1px 2px rgba(0,0,0,.06);
}
```

---

## File Structure

```
static/css/
├── base.css          ← :root tokens, reset, typography, utilities
├── layout.css        ← .layout, .sidebar, .navbar, .layout__main
├── components/
│   ├── btn.css
│   ├── card.css
│   ├── badge.css
│   ├── alert.css
│   ├── form.css      ← .form-group, .form-error, .form-actions
│   ├── modal.css
│   ├── data-table.css
│   └── pagination.css
└── pages/            ← only for truly one-off page styles
    └── dashboard.css
```

Load in `base.html` in this order. Never `@import` inside component files.

---

## Component CSS Pattern

```css
/* static/css/components/btn.css */
.btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  border: 1px solid transparent;
  border-radius: var(--radius);
  font-size: var(--text-sm);
  font-weight: 500;
  cursor: pointer;
  transition: background-color 150ms, border-color 150ms;
}

.btn--primary {
  background-color: var(--color-primary);
  color: #fff;
}
.btn--primary:hover {
  background-color: var(--color-primary-hover);
}

.btn--danger {
  background-color: var(--color-danger);
  color: #fff;
}

.btn--ghost {
  background-color: transparent;
  border-color: var(--color-border);
  color: var(--color-text);
}

.btn:disabled,
.btn[aria-disabled="true"] {
  opacity: 0.5;
  cursor: not-allowed;
}
```

---

## Utility Classes (Limited Set)

Avoid utility-heavy CSS (Tailwind style) in a Django template project — it makes templates verbose. Define a small set of utility classes for layout gaps and text alignment only:

```css
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0); }
.text-muted { color: var(--color-text-muted); }
.text-right { text-align: right; }
.mt-auto { margin-top: auto; }
.flex { display: flex; }
.flex-center { display: flex; align-items: center; justify-content: center; }
.gap-2 { gap: var(--space-2); }
.gap-4 { gap: var(--space-4); }
```

---

## Responsive Layout

Use CSS Grid for the app shell, Flexbox for component internals.

```css
/* layout.css */
.layout {
  display: grid;
  grid-template-columns: 240px 1fr;
  grid-template-rows: 1fr;
  min-height: 100vh;
}

@media (max-width: 768px) {
  .layout {
    grid-template-columns: 1fr;
  }
  .sidebar { display: none; }
  .sidebar--open { display: block; }
}
```

---

## Status Colors Convention

Map Django model status values to CSS modifier classes consistently across all components:

| Status | CSS Modifier | Color Token |
|---|---|---|
| active / approved / paid | `--active` | `--color-success` |
| inactive / terminated | `--inactive` | `--color-text-muted` |
| pending / draft | `--pending` | `--color-warning` |
| rejected / error | `--error` | `--color-danger` |

Apply via: `class="badge badge--{{ employee.status }}"` in templates.
