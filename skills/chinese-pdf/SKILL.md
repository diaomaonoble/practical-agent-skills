---
name: chinese-pdf
description: High-quality Chinese Markdown/HTML to PDF conversion with proper CJK fonts, clean pagination, and zero tofu squares (using CDP print-to-PDF or fpdf2 with system CJK fonts).
---

# Chinese Markdown / HTML to PDF Skill

## Two Proven Routes
1. **HTML → Chrome/Edge CDP `Page.printToPDF` (`scripts/html_to_pdf_cdp.py`)** *(Recommended for rich tables, badges, and callouts)*:
   - Render Markdown to clean styled HTML with `@page { size: A4; margin: 18mm; }`, `break-inside: avoid` on cards/tables, and system CJK font stacks (`"Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif`).
   - Print via headless Edge/Chrome CDP for pixel-perfect pagination.
2. **Direct Python `fpdf2` with TrueType CJK Font**:
   - Register a real system CJK `.ttf`/`.ttc` font (never rely on built-in Latin fonts, which fail on Chinese characters).

## Mandatory Visual Check
- Inspect page count and render pages to PNG (e.g. via PyMuPDF `fitz`) to verify zero clipped tables, zero tofu (`□`) glyphs, and balanced margins before delivery.
