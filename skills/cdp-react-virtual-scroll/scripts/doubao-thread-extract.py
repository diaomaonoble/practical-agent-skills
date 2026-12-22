# -*- coding: utf-8 -*-
"""扒网页聊天记录全文 -> 每标签页一个 Markdown 文件（豆包 thread 页为默认场景）。

为什么这样做（都是实测踩出来的，别改回去）：
  1) 隐藏标签页会被 Chrome/Edge 密集节流（隐藏 >5min 后 setTimeout 限到约 1 次/分钟），
     任何 `await new Promise(setTimeout)` 的异步滚动提取都会挂死。而 `scrollTop` 赋值是
     **同步**生效的 → 全程同步快照，零 await，单页 < 1s。
  2) 豆包分享 thread 页消息列表是**全量渲染**（顶部/底部 DOM 条数一致），本就不需要滚动循环；
     只有条数不一致（真有懒加载）时才提示需要激活标签页再重跑。
  3) 自写 HTML→Markdown 序列化器极易静默丢文本（文本节点没有 childNodes，递归返回空串）。
     所以每条消息都做「Markdown 去空白长度 ≥ innerText 去空白长度」的自检；不达标就
     回退 innerText 并**大声报 degraded**，绝不静默交付劣化结果。

用法：
    python doubao_thread_extract.py [输出目录] [url过滤子串]
        --port N          CDP 端口（默认 9222）
        --list            只列出匹配到的标签页，不提取
        --report PATH     另存提取报告 JSON
        --selector CSS    消息节点选择器（默认豆包的 [data-testid="send_message"],...）
        --container CSS   滚动容器选择器（默认 .flex-1.overflow-y-scroll）
        --user-sel CSS    判定"我方消息"的选择器（默认 [data-testid="send_message"]）

依赖：websocket-client（`pip install websocket-client`）。需要 Edge/Chrome 已开
      --remote-debugging-port=9222 且目标页面已登录。
退出码：0 全部成功；1 有标签页失败或出现降级；2 环境问题（CDP 不通/没有匹配标签页/缺依赖）。
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_SEL = '[data-testid="send_message"],[data-testid="receive_message"]'
DEFAULT_USER_SEL = '[data-testid="send_message"]'
DEFAULT_CONTAINER = '.flex-1.overflow-y-scroll'
DEFAULT_URL_FILTER = "doubao.com/thread/"

JS_TEMPLATE = r"""
(() => {
  const SKIP = { SVG: 1, PATH: 1, BUTTON: 1, STYLE: 1, SCRIPT: 1, CANVAS: 1, IMG: 1 };
  const tableMd = (tbl) => {
    const rows = Array.from(tbl.querySelectorAll('tr')).map(tr =>
      Array.from(tr.children).map(td =>
        serMd(td, '').replace(/\s*\n\s*/g, ' ').replace(/\|/g, '\\|').trim()));
    if (!rows.length) return '';
    const cols = Math.max.apply(null, rows.map(r => r.length));
    const pad = r => r.concat(Array(Math.max(0, cols - r.length)).fill(''));
    const out = ['| ' + pad(rows[0]).join(' | ') + ' |',
                 '| ' + Array(cols).fill('---').join(' | ') + ' |'];
    for (let i = 1; i < rows.length; i++) out.push('| ' + pad(rows[i]).join(' | ') + ' |');
    return out.join('\n');
  };
  function serMd(node, indent) {
    if (!node) return '';
    if (node.nodeType === 3) return node.nodeValue;   // ← 缺这行会静默丢 li 里的文字
    if (node.nodeType !== 1 && node.nodeType !== 9 && node.nodeType !== 11) return '';
    let out = '';
    for (const n of node.childNodes) {
      if (n.nodeType === 3) { out += n.nodeValue; continue; }
      if (n.nodeType !== 1) continue;
      const t = n.tagName;
      if (SKIP[t]) continue;
      if (/^H[1-6]$/.test(t)) out += '\n\n' + '#'.repeat(+t[1]) + ' ' + serMd(n, indent).trim() + '\n\n';
      else if (t === 'P' || t === 'SECTION') out += '\n\n' + serMd(n, indent).trim() + '\n\n';
      else if (t === 'DIV' && n.querySelector('h1,h2,h3,h4,h5,h6,table,ul,ol,blockquote,pre,p')) out += '\n\n' + serMd(n, indent).trim() + '\n\n';
      else if (t === 'BR') out += '\n';
      else if (t === 'HR') out += '\n\n---\n\n';
      else if (t === 'STRONG' || t === 'B') out += '**' + serMd(n, indent) + '**';
      else if (t === 'EM' || t === 'I') out += '_' + serMd(n, indent) + '_';
      else if (t === 'DEL' || t === 'S') out += '~~' + serMd(n, indent) + '~~';
      else if (t === 'CODE') out += '`' + serMd(n, indent) + '`';
      else if (t === 'PRE') {
        const c = n.querySelector('code') || n;
        out += '\n\n```\n' + (c.innerText || '').replace(/\s+$/, '') + '\n```\n\n';
      }
      else if (t === 'A') {
        const href = n.getAttribute('href') || '';
        const txt = serMd(n, indent).trim();
        out += href ? '[' + txt + '](' + href + ')' : txt;
      }
      else if (t === 'TABLE') out += '\n\n' + tableMd(n) + '\n\n';
      else if (t === 'UL' || t === 'OL') {
        out += '\n\n';
        let i = 1;
        for (const li of n.children) {
          if (li.tagName !== 'LI') continue;
          const marker = t === 'OL' ? (i++) + '. ' : '- ';
          let txt = '';
          const subs = [];
          for (const c of li.childNodes) {
            if (c.nodeType === 1 && (c.tagName === 'UL' || c.tagName === 'OL')) subs.push(c);
            else txt += serMd(c, indent + '  ');
          }
          out += indent + marker + txt.replace(/\s*\n+\s*/g, ' ').trim() + '\n';
          for (const s of subs) {
            const sm = serMd(s, indent + '  ').trim();
            if (sm) out += sm.split('\n').map(l => indent + '  ' + l.replace(/^\s+/, '')).join('\n') + '\n';
          }
        }
        out += '\n';
      }
      else if (t === 'BLOCKQUOTE') {
        const b = serMd(n, indent).trim();
        out += '\n\n' + b.split('\n').map(l => '> ' + l).join('\n') + '\n\n';
      }
      else out += serMd(n, indent);
    }
    return out;
  }
  const clean = (s) => s.replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
  const noWs = (s) => s.replace(/\s/g, '').length;
  // 预期正文长度：同样的节点树，但排除被刻意跳过的 UI 壳（按钮/图标等）
  const collect = (node) => {
    if (node.nodeType === 3) return node.nodeValue;
    if (node.nodeType !== 1 && node.nodeType !== 9 && node.nodeType !== 11) return '';
    let s = '';
    for (const n of node.childNodes) {
      if (n.nodeType === 1 && SKIP[n.tagName]) continue;
      s += collect(n);
    }
    return s;
  };

  const SEL = __SEL__;
  const USEL = __USER_SEL__;
  const ERRORS = [];
  const snap = () => Array.from(document.querySelectorAll(SEL)).map(e => {
    const isUser = e.matches(USEL);
    const plain = (e.innerText || '').replace(/\r/g, '').trim();
    let md = '';
    try { md = clean(serMd(e, '')); }
    catch (err) { ERRORS.push(String(err && err.message || err)); md = ''; }
    const expect = noWs(collect(e));                 // 应含正文（排除 UI 壳）
    const degraded = noWs(md) < expect;              // Markdown 语法只多不少；少 = 真丢内容
    if (degraded) md = plain;                        // 兜底但如实上报（退出码 1）
    return { role: isUser ? 'USER' : 'PEER', md: md, degraded: degraded,
             md_ns: noWs(md), plain_ns: noWs(plain), expect_ns: expect };
  });

  const c = document.querySelector(__CONTAINER__) || document.scrollingElement;
  const scrollable = !!(c && c.scrollHeight > c.clientHeight + 30);
  let A = [], B = [], C = [];
  if (c) c.scrollTop = 0;
  A = snap();
  if (scrollable) { c.scrollTop = c.scrollHeight; B = snap(); c.scrollTop = 0; C = snap(); }
  const better = (x, y) => (y.length > x.length ? y : x);
  const msgs = better(better(A, B), C);
  if (c) c.scrollTop = 0;
  return JSON.stringify({
    title: document.title, url: location.href, messages: msgs,
    top_count: A.length, bottom_count: B.length, back_count: C.length,
    scrollable: scrollable, errors: ERRORS.slice(0, 3)
  });
})()
"""


def build_js(selector, user_sel, container):
    return (JS_TEMPLATE
            .replace("__SEL__", json.dumps(selector))
            .replace("__USER_SEL__", json.dumps(user_sel))
            .replace("__CONTAINER__", json.dumps(container)))


def die(msg):
    """环境问题（CDP 不通/缺依赖/没标签页）：打印后以退出码 2 结束。"""
    print(msg, file=sys.stderr)
    raise SystemExit(2)


def cdp_endpoint(port):
    return "http://127.0.0.1:%d" % port


def list_tabs(port, url_filter):
    try:
        raw = urllib.request.urlopen(cdp_endpoint(port) + "/json", timeout=10).read()
    except (urllib.error.URLError, OSError) as e:
        die("✗ CDP 端口 %d 不通（%s）。先开 Edge 的 --remote-debugging-port=%d，"
            "或确认页面已登录。" % (port, e, port))
    tabs = json.loads(raw.decode("utf-8", "replace"))
    return [t for t in tabs
            if t.get("type") == "page" and url_filter in t.get("url", "")]


def evaluate(ws_url, expr, timeout):
    """同步执行一段 JS；不依赖页面定时器，隐藏标签页也能跑。"""
    from websocket import create_connection
    ws = create_connection(ws_url, timeout=timeout, max_size=64 * 1024 * 1024)
    try:
        ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate",
                            "params": {"expression": expr, "returnByValue": True}}))
        deadline = time.time() + timeout
        while time.time() < deadline:
            msg = json.loads(ws.recv())
            if msg.get("id") == 1:
                return msg
        raise TimeoutError("CDP 无应答（%ss）" % timeout)
    finally:
        try:
            ws.close()
        except Exception:
            pass


def safe_name(title, fallback="chat_thread"):
    name = re.sub(r"\s+", " ", title or "").strip()
    name = re.sub(r"\s*[-–|]\s*豆包(工作)?\s*[-–|]\s*豆包\s*$", "", name)
    name = name.replace(" - 豆包", "")
    name = name.replace("/", "／").replace("\\", "＼").replace(":", "：")
    name = re.sub(r'[<>|?*"]', "_", name)
    return (name[:80] or fallback).strip(" .")


def render(data, peer_label):
    msgs = data["messages"]
    lines = ["# %s" % data["title"], "",
             "- 来源：%s" % data["url"],
             "- 消息数：%d（顶部DOM %d / 拉到底 %d / 回顶部 %d，可滚动=%s）"
             % (len(msgs), data["top_count"], data["bottom_count"],
                data["back_count"], data["scrollable"]), ""]
    for i, m in enumerate(msgs, 1):
        lines += ["---", "## 【%d/%d】%s" % (i, len(msgs), "我" if m["role"] == "USER" else peer_label), "",
                  m["md"], ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="扒网页聊天记录全文 -> 每标签页一个 Markdown")
    ap.add_argument("outdir", nargs="?", default="doubao_threads", help="输出目录（默认 ./doubao_threads）")
    ap.add_argument("url_filter", nargs="?", default=DEFAULT_URL_FILTER, help="标签页 URL 过滤子串")
    ap.add_argument("--port", type=int, default=9222, help="CDP 端口（默认 9222）")
    ap.add_argument("--list", action="store_true", help="只列出匹配标签页")
    ap.add_argument("--report", metavar="PATH", help="另存提取报告 JSON")
    ap.add_argument("--selector", default=DEFAULT_SEL, help="消息节点选择器")
    ap.add_argument("--user-sel", default=DEFAULT_USER_SEL, help="判定我方消息的选择器")
    ap.add_argument("--container", default=DEFAULT_CONTAINER, help="滚动容器选择器")
    ap.add_argument("--peer-label", default="豆包", help="对方角色显示名（默认 豆包）")
    ap.add_argument("--timeout", type=int, default=60, help="单标签页超时秒数（默认 60）")
    a = ap.parse_args(argv)

    try:
        import websocket  # noqa: F401
    except ImportError:
        die("✗ 缺依赖：pip install websocket-client")

    tabs = list_tabs(a.port, a.url_filter)
    if not tabs:
        die("✗ 没找到 URL 含 %r 的标签页（--port %d）。" % (a.url_filter, a.port))
    print("匹配到 %d 个标签页" % len(tabs))
    if a.list:
        for i, t in enumerate(tabs, 1):
            print("  %d. %s\n     %s" % (i, t.get("title"), t.get("url")))
        return 0

    os.makedirs(a.outdir, exist_ok=True)
    js = build_js(a.selector, a.user_sel, a.container)
    report, failures, degraded = [], 0, 0
    for idx, t in enumerate(tabs, 1):
        rec = {"idx": idx, "title": t.get("title"), "url": t.get("url"), "ok": False}
        try:
            r = evaluate(t["webSocketDebuggerUrl"], js, a.timeout).get("result", {})
            if r.get("exceptionDetails") or not (r.get("result") or {}).get("value"):
                rec["error"] = json.dumps(r, ensure_ascii=False)[:400]
            else:
                d = json.loads(r["result"]["value"])
                msgs = d["messages"]
                bad = [i for i, m in enumerate(msgs, 1) if m["degraded"]]
                if bad:
                    degraded += 1
                    print("  ⚠️ 第 %s 条消息 Markdown 自检不达标（已回退 innerText）：%s"
                          % (bad, [m["md_ns"] for m in msgs if m["degraded"]]), flush=True)
                if d["top_count"] != d["bottom_count"]:
                    print("  ⚠️ 顶部/底部条数不一致（%d vs %d）→ 该页可能有懒加载，"
                          "把标签页切到前台后重跑" % (d["top_count"], d["bottom_count"]), flush=True)
                path = os.path.join(a.outdir, "%02d_%s.md"
                                    % (idx, safe_name(d.get("title") or t.get("title", ""))))
                text = render(d, a.peer_label)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
                rec.update({"ok": True, "file": path, "messages": len(msgs),
                            "chars": len(text), "degraded": bool(bad)})
                print("  ✓ %s  [%d 条 / %d 字符]" % (os.path.basename(path), len(msgs), len(text)),
                      flush=True)
        except Exception as e:
            rec["error"] = "%s: %s" % (type(e).__name__, e)
        if not rec["ok"]:
            failures += 1
        report.append(rec)
        if not rec["ok"]:
            print("  ✗ %s\n     %s" % (rec["title"], rec.get("error")), flush=True)

    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    ok = len(report) - failures
    print("完成 %d/%d，输出目录：%s%s"
          % (ok, len(report), os.path.abspath(a.outdir),
             "（%d 个标签页存在降级）" % degraded if degraded else ""))
    return 0 if not failures and not degraded else 1


if __name__ == "__main__":
    sys.exit(main())
