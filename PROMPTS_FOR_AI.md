# 给 AI 的精准接手提示词（PROMPTS_FOR_AI）

<!-- DIRECT_DOWNLOAD_START -->
## 📦 官方免 Git 直链下载（国内朋友可直接下载压缩包，带防篡改 SHA-256 校验）

- **Release 发布页**：https://github.com/diaomaonoble/practical-agent-skills/releases/tag/v1.0.0
- **压缩包直链（26 KB）**：https://github.com/diaomaonoble/practical-agent-skills/releases/download/v1.0.0/Practical-Agent-Skills-v1.0.0.zip
- **校验文件直链**：https://github.com/diaomaonoble/practical-agent-skills/releases/download/v1.0.0/CHECKSUMS.sha256
- **整包 SHA-256**：`F7D5D49E66500DB6A14FB7B95FDB11F5D6AB653DDB314D87B931722BD23315FF`

> **免折腾提示**：不需要会用 `git`！直接点上方压缩包直链下载（若网络访问 GitHub 较慢，可开代理或用常用下载器拉取），**落盘后先核对 SHA-256 严格等于 `F7D5D49E66500DB6A14FB7B95FDB11F5D6AB653DDB314D87B931722BD23315FF`** 再解压；然后把整个解压目录交给你的本机 AI（Claude Code / Antigravity / Cursor / Codex / Hermes / Trae）并复制下方提示词即可全自动跑通！
<!-- DIRECT_DOWNLOAD_END -->


> 适用对象：Claude Code、Antigravity、Hermes、Cursor、Codex 等 AI Agent。

---

## 场景一：一键把全部（或指定）实战技能装到我的 AI 技能库

```text
请帮我安装开源技能合集 practical-agent-skills：
- 仓库地址：https://github.com/diaomaonoble/practical-agent-skills

请执行以下操作：
1. 克隆仓库并浏览 `README.md` 里的 7 套技能目录。
2. 把我需要的技能（默认全部 7 套，或只装我指定的几个）复制到当前 AI 的 skills 目录中，保留完整的 `SKILL.md` 与 `scripts/` 子目录。
3. 对每个技能里的 Python 脚本跑一次 `python -m py_compile` 确认语法正常，并告诉我每个技能在什么场景下会自动触发。
```

---

## 场景二：发布我自己的开源包之前，用 `skill-packaging` 跑零泄露隐私审计

```text
请加载 `practical-agent-skills` 中的 `skill-packaging` 技能，对我准备分享的目录 `<填目录路径>` 执行发前安全与可移植性审计：
1. 检查并清除所有本机绝对路径（注意用 `(?<![A-Za-z0-9_])[A-Z]:[\/]` 避免误报 `https://`）、真实姓名、邮箱、Cookie、Token、API Key、临时 `work/` 缓存。
2. 在独立干净的临时目录跑一遍脚本语法检查与最小测试，确认脱离原机器仍可正常运行。
3. 给我一份明确的 0 命中审计清单后，我再决定是否发布。
```

---

## 场景三：用 `engineering-cybernetics-ops` 跑一个大型多波次自动化任务

```text
接下来这个批量采集/批量处理任务数据量很大，请严格加载 `practical-agent-skills` 里的 `engineering-cybernetics-ops` 技能：
1. 先切分目标清单并建立可续跑的状态文件（记录 X/Y 进度）。
2. 每个子任务结束后必须跑真实脚本探针（`verify_leaf.py` 思路）核验内容完整性，不能口头宣称完成。
3. 对降级/缺损项自动隔离重跑，直到全局验收 0 缺失、0 损坏再向我收尾汇报。
```

---

> ⭐ **跑通后觉得好用？** 欢迎顺手给仓库 [diaomaonoble/practical-agent-skills](https://github.com/diaomaonoble/practical-agent-skills) 点个右上角 **Star** 收藏防走丢，后续发新版也能第一时间找到！
