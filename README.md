# Practical Agent Skills (实战派 AI Agent 技能精选包)

> **Battle-tested, zero-fluff Agent Skills distilled from real engineering workflows — compatible with Claude Code, Antigravity, Hermes, Cursor, and Codex.**  
> **从真实工程踩坑中提炼的 7 套实战型 AI Agent 技能包（含配套可执行脚本），开箱即用。**

## Included Skills (包含 6 套实战技能)

| # | Skill | Problem It Solves | Scripts Included |
|---|---|---|---|
| 1 | [`cdp-react-virtual-scroll`](./skills/cdp-react-virtual-scroll) | Extracting **100% complete data** from React virtualized lists via CDP without dropping off-screen items | `cdp-wait-tab-ready.py`, `doubao-thread-extract.py`, `extract-react-state-data.js` |
| 2 | [`html-data-dashboard`](./skills/html-data-dashboard) | Generating zero-dependency, mobile-readable single-file interactive HTML dashboards + layout QA | `qa_html_layout.py` |
| 3 | [`chinese-pdf`](./skills/chinese-pdf) | Crisp Chinese Markdown/HTML → PDF conversion with proper CJK fonts and zero tofu squares | `html_to_pdf_cdp.py` |
| 4 | [`offline-html-archive-packaging`](./skills/offline-html-archive-packaging) | Packaging multi-file HTML archives into mobile-friendly single-file HTML or EPUB | Method & verification checklist |
| 5 | **`agent-engineering-cybernetics`** *(已独立建仓)* | Closed-loop multi-agent engineering control system (Blackboard + State Machine + Policy Governor + Sensors) | 👉 [独立仓库](https://github.com/diaomaonoble/agent-engineering-cybernetics) |
| 6 | [`browser-interaction-recording`](./skills/browser-interaction-recording) | Aligning human browser clicks/hovers/APIs/narration into clean AI handoff bundles | Handoff contract & redaction spec |
| 7 | [`skill-packaging`](./skills/skill-packaging) | Zero-leak privacy audit, hardcoded-path stripping, and cold-directory packaging verification | `pack_audit.py` |

## Installation

Copy any skill folder (or all of `skills/*`) into your AI Agent's skills directory:
- **Claude Code / Codex / Universal**: `~/.agents/skills/`
- **Antigravity**: `~/.gemini/antigravity/skills/` or `~/.agents/skills/`
- **Hermes Agent**: `$HERMES_HOME/skills/`

> **想让 AI 自己挑选并安装？** 直接复制 [PROMPTS_FOR_AI.md](./PROMPTS_FOR_AI.md) 里的提示词即可。

## License
MIT
