#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Wait until a CDP-opened tab has REALLY committed navigation, then report
the message-container state. Read-only: never sends messages, never mutates
page business data.

Why this exists (2026-09-22):
  PUT /json/new?<url> returns a target whose `url` field is ALREADY the final
  URL, but the document has not committed navigation yet. Polling loops that
  match on `t['id'] == created['id']` return on the FIRST iteration and then
  evaluate against a stale `about:blank` doc -> "页面身份不符: about:blank".
  Also: at T+0 readyState is ALREADY 'complete', so readyState alone is a lie.
  Readiness requires (final url) AND (readyState complete) AND (message container exists).
  Container must be found by .list_items, NOT by overflow height -- short
  conversations never overflow, and the overflow heuristic silently yields 0 messages.

Usage:
  # attach to an already-open tab (default: never creates anything)
  python cdp-wait-tab-ready.py <chat_id> [--port 9222] [--timeout 60]
  python cdp-wait-tab-ready.py <full_url>
  # open the tab if it is not already open
  python cdp-wait-tab-ready.py <chat_id> --create

Exit codes: 0 ready, 2 timeout, 3 env problem (CDP unreachable / no target).
"""
import argparse
import json
import sys
import time
import urllib.request

try:
    from websocket import create_connection
except ImportError:
    print('need: pip install websocket-client', file=sys.stderr)
    sys.exit(3)


def get_json(port, path=''):
    with urllib.request.urlopen(f'http://127.0.0.1:{port}/json{path}', timeout=10) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))


def find_page(port, needle):
    """Return (target or None) for a *page* target whose url contains needle.

    NOTE: /json also returns iframe/worker/other targets whose urls can match.
    Always filter type == 'page'.
    """
    for t in get_json(port):
        if t.get('type') == 'page' and needle in t.get('url', ''):
            return t
    return None


def create_tab(port, url):
    req = urllib.request.Request(f'http://127.0.0.1:{port}/json/new?{url}', method='PUT')
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))


class Conn:
    def __init__(self, ws_url):
        self.ws = create_connection(ws_url, timeout=25, max_size=64 * 1024 * 1024)
        self.seq = 0

    def eval(self, expr):
        self.seq += 1
        i = self.seq
        self.ws.send(json.dumps({'id': i, 'method': 'Runtime.evaluate',
                                 'params': {'expression': expr, 'returnByValue': True}}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get('id') == i:
                r = m.get('result', {})
                if r.get('exceptionDetails'):
                    raise RuntimeError(r['exceptionDetails'])
                return (r.get('result') or {}).get('value')

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


PROBE = ('({u:location.href, r:document.readyState, t:document.title,'
         ' li:document.querySelectorAll(".list_items").length,'
         ' rows:document.querySelectorAll(".v_list_row").length,'
         ' body:document.body?document.body.innerText.length:0})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('target', help='chat id, or full URL')
    ap.add_argument('--port', type=int, default=9222)
    ap.add_argument('--timeout', type=float, default=60)
    ap.add_argument('--create', action='store_true',
                    help='create the tab if missing (default: only attach if already open)')
    a = ap.parse_args()

    # normalise
    if a.target.startswith('http'):
        url = a.target
        needle = url
    elif '/' in a.target:
        url = f'https://www.doubao.com{a.target}' if a.target.startswith('/') else a.target
        needle = a.target
    else:
        needle = f'/chat/{a.target}'
        url = f'https://www.doubao.com/chat/{a.target}'

    try:
        get_json(a.port, '/version')
    except Exception as e:
        print(f'CDP unreachable on {a.port}: {e}', file=sys.stderr)
        return 3

    t = find_page(a.port, needle)
    if not t and a.create:
        created = create_tab(a.port, url)
        print(f'created tab {created.get("id")} (url field already = {created.get("url")!r} '
              f'-- NOT necessarily committed)', file=sys.stderr)
        # re-resolve the page target by URL; never trust the create response
        deadline = time.time() + 15
        while time.time() < deadline and not t:
            t = find_page(a.port, needle)
            if not t:
                time.sleep(0.3)
    if not t:
        print(f'no page target matching {needle!r} (use --create to open it)', file=sys.stderr)
        return 3

    ws_url = t.get('webSocketDebuggerUrl')
    if not ws_url:
        print('target has no webSocketDebuggerUrl', file=sys.stderr)
        return 3

    c = Conn(ws_url)
    try:
        deadline = time.time() + a.timeout
        last = None
        while time.time() < deadline:
            try:
                st = c.eval(PROBE)
            except Exception:
                st = None
            last = st
            if st and st.get('u', '').endswith(needle) and st.get('r') == 'complete' \
                    and st.get('li') and st.get('rows'):
                print(json.dumps({'ready': True, 'probe': st}, ensure_ascii=False, indent=2))
                return 0
            time.sleep(0.8)
        print(json.dumps({'ready': False, 'reason': 'timeout', 'last_probe': last},
                         ensure_ascii=False, indent=2), file=sys.stderr)
        return 2
    finally:
        c.close()


if __name__ == '__main__':
    sys.exit(main())
