#!/usr/bin/env python3
"""无依赖 stdio SMOKE 测试：initialize → tools/list → scan_zh 调用。

用法：
    python3 tests/smoke.py                 # 默认用当前环境 python -m zh_style_mcp.server
    python3 tests/smoke.py uvx zh-style-mcp
"""
import json
import subprocess
import sys
import threading
import queue

SAMPLE = (
    "## 先说结论\n\n"
    "随着数字化转型的深入，赋能业务成为企业的重要抓手。本文介绍一下这个底层逻辑。\n\n"
    "不是工具不好用而是模型选错了。我们要做的是把闭环打通。\n"
)


def main() -> int:
    cmd = sys.argv[1:] or [sys.executable, "-m", "zh_style_mcp.server"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    q: "queue.Queue[str]" = queue.Queue()

    def reader():
        for line in p.stdout:
            q.put(line)
        q.put("")

    threading.Thread(target=reader, daemon=True).start()

    def send(obj):
        p.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        p.stdin.flush()

    def recv(id_):
        while True:
            line = q.get(timeout=60)
            if not line:
                raise RuntimeError("server closed stdout; stderr=" + p.stderr.read())
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == id_:
                return msg

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                     "clientInfo": {"name": "smoke", "version": "0.1"}}})
    init = recv(1)
    assert "result" in init, init
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tools = recv(2)
    names = [t["name"] for t in tools["result"]["tools"]]
    print("tools:", names)

    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
          "params": {"name": "scan_zh", "arguments": {"text": SAMPLE}}})
    res = recv(3)
    text = res["result"]["content"][0]["text"]
    print(text[:600])
    ok = ("命中合计" in text) and ("赋能" in text) and ("不是A而是B" in text)
    print("SMOKE_OK" if ok else "SMOKE_FAIL")
    p.terminate()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
