---
name: offline-html-archive-packaging
description: Package multi-file HTML document collections into mobile-friendly single-file HTML or EPUB archives so local hyperlinks work without broken file:// navigation.
---

# Offline HTML Archive Packaging Skill

## Why Multi-File HTML Breaks on Mobile
Mobile browsers (Android/iOS) sandbox `file://` URLs: clicking a relative link `<a href="chapter2.html">` or loading external `./images/fig1.png` frequently fails or renders blank.

## Packaging Strategies
1. **Single-File Self-Contained HTML** (for collections `<= 25 MB`):
   - Inline CSS and JS, convert local images to Base64 `data:` URIs, rewrite cross-page links to `#section-id` anchors, and add a collapsible sidebar Table of Contents + full-text client-side search.
2. **Standard EPUB 3** (for large books / multi-hundred-chapter archives):
   - Preserve chapter hierarchy, footnotes, and internal anchors cleanly inside a compressed `.epub` container readable by Apple Books, ReadEra, Koreader, and Moon+ Reader.

## Acceptance Checklist
- Zero external `http(s)://` asset dependencies when offline.
- Every internal TOC link and footnote anchor resolves to an existing target ID.
- Tested directly in an offline browser or EPUB reader before shipping.
