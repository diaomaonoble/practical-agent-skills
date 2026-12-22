---
name: browser-interaction-recording
description: Record human browser demonstrations (clicks, hovers, network/API calls, optional narration) and align them into a clean, reproducible AI handoff bundle.
---

# Browser Interaction Recording & AI Handoff Skill

## Purpose
When teaching an AI agent a complex enterprise web workflow (SaaS, ERP, admin consoles), screenshots alone miss hover menus, dynamic selectors, and backing API payloads.

## Handoff Bundle Contract
1. **Capture Three Aligned Streams**:
   - DOM interaction events (`click`, `hover`, `input`, `navigation` with timestamps and stable selectors).
   - Network/XHR/Fetch API requests & response schemas (with auth headers/cookies automatically redacted!).
   - Optional human voice narration transcript aligned by timestamp.
2. **Explain by Business Meaning**: Map raw click sequences into structured workflow steps, explicitly distinguishing **confirmed selectors/APIs** from **noise/uncertain dynamic IDs**.
3. **Verify Output on Disk**: Confirm every referenced screenshot, transcript, and JSON manifest exists and passes privacy redaction before handing off.
