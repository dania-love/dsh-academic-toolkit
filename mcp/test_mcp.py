#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Protocol-level self-test for the academic MCP server (stdlib only).

Usage:  python mcp/test_mcp.py
It spawns mcp/server.py over stdio, runs initialize / tools/list / tools/call
(academic_engines_status + an unknown-tool error check), and prints PASS/FAIL.
It never starts MATLAB or Origin.
"""
import json
import os
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "server.py")


def main():
    p = subprocess.Popen(
        [sys.executable, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, cwd=HERE,
    )
    lines = []
    lock = threading.Lock()

    def reader():
        for raw in iter(p.stdout.readline, b""):
            s = raw.decode("utf-8", "replace").strip()
            if s:
                with lock:
                    lines.append(s)

    threading.Thread(target=reader, daemon=True).start()

    def send(obj):
        p.stdin.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
        p.stdin.flush()

    def wait(i, timeout=30):
        import time
        end = time.time() + timeout
        while time.time() < end:
            with lock:
                for s in lines:
                    try:
                        m = json.loads(s)
                    except Exception:
                        continue
                    if m.get("id") == i:
                        return m
            time.sleep(0.05)
        raise TimeoutError("no response for id %s" % i)

    failures = []

    def check(cond, label):
        print(("PASS  " if cond else "FAIL  ") + label)
        if not cond:
            failures.append(label)

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2026-07-28", "capabilities": {},
                         "clientInfo": {"name": "academic-mcp-selftest", "version": "1.0"}}})
        r = wait(1)
        res = r.get("result") or {}
        check(res.get("serverInfo", {}).get("name") == "dsh-academic-mcp", "initialize: serverInfo.name")
        check(res.get("protocolVersion") == "2025-06-18", "initialize: newer request falls back to 2025-06-18")
        check("tools" in res.get("capabilities", {}), "initialize: tools capability")
        check(bool(res.get("instructions")), "initialize: instructions present")

        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools = (wait(2).get("result") or {}).get("tools") or []
        names = sorted(t["name"] for t in tools)
        expect = sorted(["academic_engines_status", "academic_figure_matlab", "academic_figure_origin",
                         "academic_figure_similarity", "academic_docx"])
        check(names == expect, "tools/list: 5 tools %s" % names)
        check(all(t.get("inputSchema", {}).get("type") == "object" for t in tools), "tools/list: inputSchema object")
        check(all(t.get("annotations") for t in tools), "tools/list: annotations present")

        send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
              "params": {"name": "academic_engines_status", "arguments": {}}})
        r = wait(3, 90)
        result = r.get("result") or {}
        payload = None
        for c in result.get("content", []):
            if c.get("type") == "text":
                try:
                    payload = json.loads(c["text"])
                except Exception:
                    pass
        check(result.get("isError") is not True, "status call: not error")
        check(bool(payload and payload.get("ok") is True), "status call: payload.ok")
        if payload:
            print("      status:", payload.get("message"))

        send({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
              "params": {"name": "no_such_tool", "arguments": {}}})
        r = wait(4)
        check((r.get("result") or {}).get("isError") is True, "unknown tool: isError true")

        send({"jsonrpc": "2.0", "id": 5, "method": "no_such_method", "params": {}})
        r = wait(5)
        check((r.get("error") or {}).get("code") == -32601, "unknown method: -32601")
    finally:
        try:
            p.stdin.close()
        except Exception:
            pass
        try:
            p.wait(timeout=5)
        except Exception:
            p.kill()

    print("RESULT:", "ALL PASS" if not failures else ("FAILED: " + "; ".join(failures)))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
