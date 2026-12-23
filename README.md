# Practical Agent Skills (实战派 AI Agent 技能精选包)

<!-- DIRECT_DOWNLOAD_START -->
## 📦 官方免 Git 直链下载（国内朋友可直接下载压缩包，带防篡改 SHA-256 校验）

- **Release 发布页**：https://github.com/diaomaonoble/practical-agent-skills/releases/tag/v1.0.0
- **压缩包直链（26 KB）**：https://github.com/diaomaonoble/practical-agent-skills/releases/download/v1.0.0/Practical-Agent-Skills-v1.0.0.zip
- **校验文件直链**：https://github.com/diaomaonoble/practical-agent-skills/releases/download/v1.0.0/CHECKSUMS.sha256
- **整包 SHA-256**：`F7D5D49E66500DB6A14FB7B95FDB11F5D6AB653DDB314D87B931722BD23315FF`

> **免折腾提示**：不需要会用 `git`！直接点上方压缩包直链下载（若网络访问 GitHub 较慢，可开代理或用常用下载器拉取），**落盘后先核对 SHA-256 严格等于 `F7D5D49E66500DB6A14FB7B95FDB11F5D6AB653DDB314D87B931722BD23315FF`** 再解压；然后把整个解压目录交给你的本机 AI（Claude Code / Antigravity / Cursor / Codex / Hermes / Trae）并复制下方提示词即可全自动跑通！
<!-- DIRECT_DOWNLOAD_END -->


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

## ⭐ 支持与交流

如果这个工具帮你省下了时间，欢迎顺手点一下右上角的 **⭐ Star** 收藏防走丢，也让更多有需要的朋友看到！  
遇到问题或有改进想法，欢迎直接提 [Issue](https://github.com/diaomaonoble/practical-agent-skills/issues) 或 PR。

## License
MIT
