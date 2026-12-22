# -*- coding: utf-8 -*-
"""HTML 布局 DOM 质检（视觉辅助模型读不了本地图时的替代验证）

用法:
  python qa_html_layout.py <in.html> [--expect 关键词1] [--expect 关键词2] ... [--width 1250]

检查项:
  1. 水平溢出: .card/.gate/.row/.cost .c 等盒子 getBoundingClientRect 不超出 .wrap 边界
  2. 相邻 .row 垂直重叠
  3. 每个 --expect 关键词必须出现在 body.innerText（关键文案/已修正措辞在不在）
exit 0 = 全过; exit 1 = 有问题（打印明细）。需本机 Edge CDP 9222 在线。
"""
import sys, json, time, argparse, urllib.request, urllib.parse
import websocket

CDP = "http://127.0.0.1:9222"

def http_json(url, data=None, method=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"Content-Type": "application/json"}, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=10).read())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--expect", action="append", default=[])
    ap.add_argument("--width", type=int, default=1250)
    ap.add_argument("--height", type=int, default=2600)
    a = ap.parse_args()

    src = a.html.replace("\\", "/")
    url = "file:///" + urllib.parse.quote(src, safe="/:")
    try:
        tabs = http_json(CDP + "/json/new?" + urllib.parse.quote(url, safe=""), method="PUT")
    except Exception as e:
        print(f"❌ CDP 不可用(9222): {e}")
        sys.exit(1)
    tid = tabs["id"]
    ws = websocket.create_connection(tabs["webSocketDebuggerUrl"], timeout=40)
    mid = 0
    def cmd(m, p=None):
        nonlocal mid
        mid += 1
        ws.send(json.dumps({"id": mid, "method": m, "params": p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == mid:
                return msg
    try:
        cmd("Emulation.setDeviceMetricsOverride",
            {"width": a.width, "height": a.height, "deviceScaleFactor": 1, "mobile": False})
        time.sleep(2.2)
        expr = """(() => {
          const wrap = document.querySelector('.wrap');
          if (!wrap) return JSON.stringify({fatal: 'no .wrap'});
          const wr = wrap.getBoundingClientRect();
          const bad = [];
          document.querySelectorAll('.card,.gate,.arrow,.cost .c,.row > *').forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.width === 0 && r.height === 0) return;
            if (r.right > wr.right + 3 || r.left < wr.left - 3) bad.push('X溢出 ' + el.className + ' R:' + Math.round(r.right) + ' wrapR:' + Math.round(wr.right));
          });
          const rows = document.querySelectorAll('.row');
          let overlap = 0;
          for (let i = 0; i < rows.length - 1; i++) {
            const a = rows[i].getBoundingClientRect(), b = rows[i + 1].getBoundingClientRect();
            if (b.top > 0 && a.bottom > b.top + 1) overlap++;
          }
          return JSON.stringify({h: document.body.scrollHeight, overflow: bad, rowOverlap: overlap});
        })()"""
        r = cmd("Runtime.evaluate", {"expression": expr, "returnByValue": True})
        res = json.loads(r["result"]["result"]["value"])
        # 关键词检查
        r2 = cmd("Runtime.evaluate", {"expression": "document.body.innerText", "returnByValue": True})
        text = r2["result"]["result"]["value"] or ""
    finally:
        ws.close()
        try:
            http_json(CDP + "/json/close/" + tid)
        except Exception:
            pass

    ok = True
    if res.get("fatal"):
        print("❌", res["fatal"]); ok = False
    if res.get("overflow"):
        ok = False
        for b in res["overflow"]:
            print("❌", b)
    if res.get("rowOverlap"):
        ok = False
        print(f"❌ 相邻 .row 重叠 {res['rowOverlap']} 处")
    if not res.get("overflow") and not res.get("rowOverlap"):
        print(f"✅ 布局: 无水平溢出/重叠, 内容高 {res.get('h')}px")
    for kw in a.expect:
        if kw in text:
            print(f"✅ 含关键词: {kw}")
        else:
            ok = False
            print(f"❌ 缺关键词: {kw}")
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
