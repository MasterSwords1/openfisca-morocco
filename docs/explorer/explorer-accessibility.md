# Explorer accessibility

The Legislation Explorer is the public face of the project. This page records
its WCAG 2.1 AA audit, the fixes, how to re-run the audit, and the decision on
Arabic/RTL.

## Method

- axe-core 4.14.1 in headless Chrome, through the script in `explorer/a11y/`
  (`node audit.js <label>=<url>...`), restricted to the `wcag2a`, `wcag2aa`,
  `wcag21a` and `wcag21aa` tags.
- Audited 2026-12-14 against the Explorer built from the pinned upstream
  commit `8a93870` plus `explorer/patches/legislation-explorer.patch`.
- Pages: the home page, a parameter page (`/impot_revenu.bareme`), a
  variable page (`/age`) and the simulate page (`/simulate`).
- The script exits non-zero on a critical or serious violation.

## Findings and fixes

Before the fixes, every page reported the same three rules (plus code
highlighting on the variable page):

| Rule | Impact | Nodes | Cause | Fix |
|---|---|---|---|---|
| `html-has-lang` | serious | 1 | `<html>` had no `lang` | `src/server/html-document.jsx` takes the request locale (already in `state.locale`) and renders `<html lang={locale}>`; `render.jsx` passes it |
| `color-contrast` | serious | 3 | Bootstrap link `#337ab7` on the `#eee` jumbotron (≈4.2:1) | `header.jumbotron a { color: #23527c }` (≈7.5:1) |
| `color-contrast` | serious | up to 9 | highlight.js github-gist strings `#df5000` on `#f5f5f5` (≈3.7:1) | `.hljs-string { color: #b84400 }` (≈5.0:1) |
| `color-contrast` | serious | 1 | github-gist comments `#969896` on `#f5f5f5` (≈2.7:1) | `.hljs-comment { color: #5f6368 }` (≈5.6:1) |
| `meta-viewport` | moderate | 1 | `user-scalable=no` disabled zoom | viewport is now `width=device-width, initial-scale=1.0` |

After the fixes, all three pages report **no WCAG 2.1 AA violations**
(home 22 passes, parameter 24, variable 11). The simulate page added for #148
was checked on 2026-12-16 with the same axe tags and reports no violations.

The fixes live in `explorer/patches/legislation-explorer.patch`, so they are
applied to the pinned upstream at build time.

## Re-running the audit

```sh
docker compose -f explorer/docker-compose.yml up -d --build
cd explorer/a11y && npm ci
node audit.js \
  home=http://127.0.0.1:2020/ \
  parameter=http://127.0.0.1:2020/impot_revenu.bareme \
  variable=http://127.0.0.1:2020/age \
  simulate=http://127.0.0.1:2020/simulate
docker compose -f explorer/docker-compose.yml down
```

`CHROME_PATH` selects the browser when it is not at the usual location.

CI runs exactly this in `.github/workflows/explorer-a11y.yml` on every change
under `explorer/` (and on demand): it builds the stack, waits for the home
page, runs the three pages and stops the stack. The job fails on a critical or
serious finding.

## Limits

axe catches a subset of WCAG. The following were checked by hand or are still
open:

- Keyboard: tabbing reaches every interactive element in a sensible order with
  a visible focus ring (the search text input relies on the browser's default
  focus styling).
- Text alternative: the timeline chart is an SVG with `role="img"`,
  `aria-label` and a `<title>` that names its points.
- Open: a screen-reader pass with a real assistive technology, and a manual
  review of heading order and form error messages.

## Arabic and RTL

**Decision (2026-12-14, issue #82): not in scope for now.** The Explorer stays
English/French, and this audit changed nothing about direction.

What a proper Arabic/RTL version costs, based on the current code:

| Item | State today | Work needed |
|---|---|---|
| UI strings | 85 keys in `en.json`, plus config strings, English and French only | Professional Arabic translation of every key, reviewed by an Arabic speaker |
| Layout direction | Bootstrap 3, float-based `col-md-*`, `pull-left/right` | Bootstrap 3 has no official RTL build: an RTL fork or a direction-aware stylesheet |
| Charts | timeline SVG drawn left to right | Mirror the axis or keep it LTR deliberately, with labels in Arabic |
| Identifiers | parameter and variable names are Latin (`impot_revenu.bareme`) | Bidi isolation (`<bdi>`) so Arabic text around them does not reorder them |
| Dates and numbers | `react-intl` with the request locale | Arabic locale data and a review of the Arabic-Indic digit choice |
| Testing | axe audit above | RTL-specific visual checks and a screen-reader pass in Arabic |

The prize is real: the model's audience is Arabic-speaking. But it needs a
maintainer who can review Arabic and own the RTL layout; doing it half-way
(Arabic text in an LTR shell) is worse than not doing it. The accessibility
fixes above are independent of it and already help Arabic speakers who use
the English/French interface with a screen reader.
