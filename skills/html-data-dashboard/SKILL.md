---
name: html-data-dashboard
description: Turn structured datasets, research tables, or status reports into crisp, zero-dependency, mobile-readable single-file interactive HTML dashboards.
---

# Single-File Interactive HTML Data Dashboard Skill

## Core Rules
1. **Zero External Runtime Dependencies**: Bundle CSS/JS inline (or degrade cleanly offline) so the HTML opens directly via `file://` on desktop and mobile phones.
2. **Information Hierarchy First**: KPI summary strip → filter/search controls → interactive table/cards → expandable raw evidence drawer.
3. **Mobile & High-DPI Readability**: Base body font `>= 15px–16px`, strong contrast, responsive stacking (`@media (max-width: 768px)`), zero horizontal overflow.
4. **Layout QA (`scripts/qa_html_layout.py`)**: Always audit generated HTML for broken tags, horizontal clipping, empty charts, or unescaped JSON before delivery.
