#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
极简 MCP 服务器(stdio JSON-RPC 2.0),暴露 friendly_fetch / friendly_search。
零第三方依赖;实现 MCP 核心方法:initialize / notifications/initialized /
tools/list / tools/call。

用法(作为 MCP 子进程接入任意支持 stdio 的 MCP 客户端):
  python3 mcp_server.py

例(在客户端配置中):
  {"mcpServers": {"ai-friendly-router": {"command": "python3",
   "args": ["/path/to/scanner/mcp_server.py"]}}}
"""
import json
import sys

import router

SERVER_INFO = {"name": "ai-friendly-router", "version": "0.1.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "friendly_fetch",
        "description": ("合规抓取单个 URL:先查 AI 友好度索引。红名单/反 AI 源拒绝抓取"
                        "并给出替代建议;绿/黄名单按策略抓取,返回正文与友好度元数据。"
                        "绝不绕过任何访问控制。"),
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "目标 URL"}},
            "required": ["url"],
        },
    },
    {
        "name": "friendly_search",
        "description": ("合规搜索规划:基于 AI 友好度索引,为查询返回可用(绿/黄)来源与"
                        "需避坑(红)来源,指导 Agent 优先走友好/带加速机制的源。"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索查询"},
                "topk": {"type": "integer", "description": "返回可用来源上限", "default": 8},
            },
            "required": ["query"],
        },
    },
]


def _text(obj):
    return {"content": [{"type": "text",
                         "text": json.dumps(obj, ensure_ascii=False, indent=2)}]}


def handle(msg):
    """返回 (result_dict | None, is_error)。None 表示无需回包(通知)。"""
    method = msg.get("method")
    params = msg.get("params", {}) or {}
    has_id = msg.get("id") is not None

    if method == "initialize":
        return {"protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO}, False

    if method in ("notifications/initialized", "initialized",
                  "notifications/cancelled"):
        return None, False  # 通知:不回包

    if method == "tools/list":
        return {"tools": TOOLS}, False

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {}) or {}
        try:
            if name == "friendly_fetch":
                return _text(router.friendly_fetch(args.get("url", ""))), False
            if name == "friendly_search":
                return _text(router.friendly_search(args.get("query", ""),
                                                     args.get("topk", 8))), False
            return {"content": [{"type": "text", "text": f"unknown tool: {name}"}],
                    "isError": True}, True
        except Exception as e:  # noqa: BLE001
            return {"content": [{"type": "text", "text": f"error: {e}"}],
                    "isError": True}, True

    # 未知方法
    if has_id:
        return {"content": [{"type": "text",
                             "text": f"method not found: {method}"}],
                "isError": True}, True
    return None, False


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        if not isinstance(msg, dict):
            continue
        result, is_error = handle(msg)
        if result is None:
            continue
        if msg.get("id") is not None:
            resp = {"jsonrpc": "2.0", "id": msg["id"], "result": result}
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()