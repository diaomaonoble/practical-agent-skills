# -*- coding: utf-8 -*-
"""整包地毯式质检扫描器 — 分发资料包/技能包给他人前必跑。

用法:
    python pack_audit.py <根目录> [额外敏感词文件] [--compile] [--ziptest]

检查三类命中（只扫文本类扩展名）:
    1. 红线词/组织词    — 内置通用词 + 额外敏感词文件（每行一词，可加注释 #）
    2. 本机痕迹        — C:\\Users\\<用户名> / 开发盘路径 / wxid / .hermes 绝对路径等
    3. API key 模式    — sk-xxx / AKIDxxx 等

选项:
    --compile   顺带 py_compile 全部 .py（⚠️ 会在源目录生成 __pycache__，跑完自行清理）
    --ziptest   顺带 zipfile.testzip() 验证全部 .zip 完整性
退出码: 有命中=1，干净=0。命中后人工判断上下文（安装说明里 ~/.hermes 相对路径=OK）。
"""
import argparse
import pathlib
import re
import sys

TEXT_EXT = {".md", ".txt", ".py", ".json", ".ini", ".yaml", ".yml", ".toml",
            ".html", ".bat", ".cfg", ".csv", ".xml", ".sh"}

# 通用本机痕迹 + key 模式（跨项目通用，路径里的 <用户名> 换成实际用户名后手动加进 words）
PATTERNS = {
    "本机用户绝对路径": r"""C:\\Users\\[^"' )]+|/c/Users/[^"' )]+|C:/Users/[^"' )]+""",
    "开发盘绝对路径": r"[A-Z]:\\\\[A-Za-z0-9_\u4e00-\u9fa5]+\\\\",
    "hermes绝对路径": r"\.[\\/]hermes[\\/](?!skills|plugins|shared|scripts)",
    "wxid": r"wxid_[A-Za-z0-9]{5,}",
    "workspace哈希": r"workspace-agent-[a-f0-9]{8}|a9acc0e0",
    "API key": r"sk-[A-Za-z0-9]{20,}|AKID[A-Za-z0-9]{10,}",
    "群ID": r"\d{9,}@chatroom",
}

# 通用红线/隐私词（项目特有红线——组织名/人名/群名/外号——用额外敏感词文件传入）
WORDS = ["REPLACE_WITH_YOUR"]  # 占位符本身不算泄露，仅作扫描自检


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("words_file", nargs="?", help="额外敏感词文件，每行一个词，可加#注释")
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--ziptest", action="store_true")
    args = ap.parse_args()

    root = pathlib.Path(args.root)
    words = list(WORDS)
    if args.words_file:
        for line in pathlib.Path(args.words_file).read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if line:
                words.append(line)

    files = [p for p in root.rglob("*")
             if p.is_file() and p.suffix.lower() in TEXT_EXT]
    print(f"文本文件总数: {len(files)}")
    if args.compile:
        bad = 0
        for f in files:
            if f.suffix.lower() == ".py":
                try:
                    import py_compile
                    py_compile.compile(str(f), doraise=True)
                except py_compile.PyCompileError as e:
                    print(f"  ❌ py语法: {f}: {e}")
                    bad += 1
        print(f"py语法检查: {'全过 ✅' if bad == 0 else f'{bad} 个失败 ❌（⚠️ 检查后清理 __pycache__）'}")

    hits = {}
    for f in files:
        try:
            txt = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for w in words:
            if w and w in txt:
                hits.setdefault(f"词[{w}]", []).append(str(f))
        for name, pat in PATTERNS.items():
            if re.search(pat, txt):
                hits.setdefault(f"模式[{name}]", []).append(str(f))

    for name, fs in sorted(hits.items()):
        print(f"\n⚠️ {name} {len(set(fs))}文件:")
        for f in sorted(set(fs))[:12]:
            print("   ", f)

    if args.ziptest:
        import zipfile
        zips = [p for p in root.rglob("*.zip") if p.is_file()]
        for z in zips:
            try:
                bad = zipfile.ZipFile(z).testzip()
                print(f"{'❌损坏' if bad else '✅完整'}: {z} ({bad if bad else ''})")
            except Exception as e:
                print(f"❌打不开: {z}: {e}")

    n = sum(len(v) for v in hits.values())
    print(f"\n命中总数: {n}（0=干净。命中≠全泄露——~/.hermes 等 home 相对路径是安装说明=OK；"
          f"需人工判断上下文：绝对路径/真实key/wxid=泄露，业务示例文字=无害内容）")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
