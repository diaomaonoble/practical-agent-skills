---
name: skill-packaging
description: Package AI Agent skills and scripts for safe public sharing — strip hardcoded host paths, verify licenses, run zero-leak privacy audits, and test in a clean directory.
---

# Portable Agent Skill Packaging & Privacy Audit

## Mandatory 5-Step Release Gate
1. **Extract to Clean Staging Directory**: Never zip or publish directly from a live personal workspace containing `work/`, `.env`, cookies, or history logs.
2. **Eliminate Hardcoded Local Paths**: Replace all machine-specific paths with `Path.home()`, relative paths (`Path(__file__).resolve().parent`), or environment variables.
3. **Run Automated Privacy & Secret Scan (`scripts/pack_audit.py`)**:
   - Scan for absolute Windows/macOS user paths (`(?<![A-Za-z0-9_])[A-Z]:[\\/]`, `/Users/<name>`).
   - Scan for API keys, tokens, cookies, private group IDs, emails, and personal names.
   - Require **0 hits** before packaging.
4. **Verify Licenses & Provenance**: Include `LICENSE` and attribute any third-party components honestly.
5. **Cold-Directory Smoke Test**: Run syntax checks (`py_compile`) and offline unit tests from the staged folder to prove zero hidden dependency on the author's machine.
