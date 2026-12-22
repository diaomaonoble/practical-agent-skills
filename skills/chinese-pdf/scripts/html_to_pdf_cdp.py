# -*- coding: utf-8 -*-
"""
路线A 可复用脚本：本地 HTML → Edge CDP printToPDF → PDF 落盘 + 页数验证。

用法：
    python3 html_to_pdf_cdp.py <输入.html> <输出.pdf>
前置：Edge 以 --remote-debugging-port=9222 在跑（start_edge_cdp.sh）。
依赖：pip install websocket-client ; 验证页数需 pymupdf(fitz)（可选）。

要点（踩过的坑）：
  1. 中文/空格路径必须 urllib.parse.quote 后再拼进 file:// URL，否则导航失败。
  2. 用 HTTP PUT /json/new?<encoded-url> 直接建新标签页，比先建空白页再 Page.navigate 稳。
  3. printToPDF 返回的 base64 **在脚本内解码写文件**，不要把 base64 传回 Agent 上下文
     （几十万字符会吃爆 context）。脚本只 print 路径 + 大小 + /Count。
"""
import base64
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from websocket import create_connection

CDP = "http://127.0.0.1:9222"


def new_tab(url: str):
    """建标签页并导航到 url（中文路径已由调用方 quote）。"""
    req = urllib.request.Request(
        CDP + "/json/new?" + urllib.parse.quote(url, safe=":/?=&%"),
        method="PUT",
    )
    try:
        return json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
    except Exception as e:
        print("[/json/new] 失败:", e, "→ 回退到已有标签页查找")
        tabs = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=10).read().decode())
        page = urllib.parse.unquote(url).replace("file:///", "")
        for t in tabs:
            if page[:60] in urllib.parse.unquote(t.get("url", "")):
                return t
        return None


def print_pdf(ws_url: str, timeout=90) -> bytes:
    ws = create_connection(ws_url, timeout=30)
    ws.send(json.dumps({"id": 1, "method": "Page.printToPDF", "params": {
        # preferCSSPageSize=True 时以 HTML 里的 @page 为准，此时 paper/margin 参数不生效
        "printBackground": True, "preferCSSPageSize": True, "scale": 1.0,
        "paperWidth": 8.27, "paperHeight": 11.69,
        "marginTop": 0, "marginBottom": 0, "marginLeft": 0, "marginRight": 0,
    }}))
    data = ""
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            msg = ws.recv()
        except Exception as e:
            print("[printToPDF] recv 异常:", e)
            break
        d = json.loads(msg)
        if d.get("id") == 1:
            data = d.get("result", {}).get("data", "")
            break
    ws.close()
    return base64.b64decode(data) if data else b""


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    if not os.path.exists(src):
        sys.exit("输入不存在: %s" % src)

    url = "file:///" + urllib.parse.quote(src.replace("\\", "/"))
    tab = new_tab(url)
    if not tab:
        sys.exit("无法创建/定位标签页，确认 Edge CDP 9222 在跑")
    print("tab:", tab["id"], urllib.parse.unquote(tab.get("url", ""))[:80])
    time.sleep(7)  # 等浏览器渲染完（本地字体/长文排版）

    raw = print_pdf(tab["webSocketDebuggerUrl"])
    if not raw:
        sys.exit("printToPDF 无数据返回")
    open(out, "wb").write(raw)
    print("PDF:", out, len(raw), "bytes")
    print("pages(/Count):", [m.decode() for m in re.findall(rb"/Count\s+(\d+)", raw)][:5])

    try:  # 可选：fitz 精确页数 + 编码验证
        import fitz
        d = fitz.open(out)
        txt = "".join(p.get_text() for p in d)
        print("fitz pages:", d.page_count, "| extracted chars:", len(txt))
        print("--- head ---\n", txt[:120].replace("\n", " "))
        print("--- tail ---\n", txt[-120:].replace("\n", " "))
    except ImportError:
        pass


if __name__ == "__main__":
    main()
