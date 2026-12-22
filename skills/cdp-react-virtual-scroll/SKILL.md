---
name: cdp-react-virtual-scroll
description: Extract 100% complete data from React virtual-scroll web apps via Chrome DevTools Protocol (CDP) without missing off-screen rows.
---

# React Virtual-Scroll Complete Extraction via CDP

## Why Standard Scrapers Miss Data
React virtualized lists (`react-window`, `react-virtualized`, custom infinite scrollers) unmount off-screen DOM nodes. Reading `document.body.innerText` or `outerHTML` captures only the visible viewport (~10–20 items) while silently dropping the rest.

## Three-Step Complete Extraction Pattern
1. **Wait for Real Ready State (`scripts/cdp-wait-tab-ready.py`)**: Never use fixed `sleep()`; poll CDP DOM readiness and container hydration.
2. **Prefer React Fiber / State Extraction (`scripts/extract-react-state-data.js`)**: Inspect `__reactFiber$` / `__reactProps$` on the scroll container to read the full backing array directly in one synchronous snapshot when available.
3. **Synchronous Incremental Scroll Snapshot (`scripts/doubao-thread-extract.py`)**: When state is chunk-loaded on scroll, scroll step-by-step with overlap, capture each viewport **synchronously** (never rely on async promises in hidden/background tabs), and deduplicate by stable item key/index rather than lossy text hashes.

## Verification Gate
- Compare extracted item count against the page's visible total counter or scroll height convergence (`>= 3` consecutive zero-new-item steps at bottom).
