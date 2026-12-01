# -*- coding: utf-8 -*-
"""圭表 MCP 服务壳：JSON-RPC 2.0 over stdio，纯标准库，零第三方依赖。

把圭表五件套暴露为 MCP 工具，供 AI 客户端在收束 DONE 前调用：
  guibiao_verify_products  产物机验——核验文件落盘与内容特征
  guibiao_fake_done_check  假完成兜底——零工具调用且答复含代码围栏
  guibiao_think_idle_eval  思考空转判定——连续 think 不动手
  guibiao_ledger_append    哈希链台账追加
  guibiao_ledger_verify    哈希链台账校验
  guibiao_parse_action     宽容动作解析
"""
from __future__ import annotations

import json
import sys

from . import __version__
from .products import verify_products
from .fake_done import is_fake_done, FAKE_DONE_MSG
from .think_idle import THINK_IDLE_NUDGE, THINK_IDLE_MSG
from .ledger import HashLedger
from .parse_action import parse_action

SERVER_INFO = {"name": "guibiao-invariant", "version": __version__}


def _tool_verify_products(specs, workspace):
    problems = verify_products(specs, workspace)
    return {"ok": not problems, "problems": problems,
            "verdict": "PASS" if not problems else "BLOCKED"}


def _tool_fake_done_check(tool_seen, answer):
    fake = bool(is_fake_done(bool(tool_seen), str(answer)))
    return {"fake_done": fake,
            "message": FAKE_DONE_MSG if fake else "",
            "verdict": "FAKE_DONE" if fake else "OK"}


def _tool_think_idle_eval(consecutive_thinks, tool_seen):
    thinks = int(consecutive_thinks)
    seen = bool(tool_seen)
    nudge = (thinks >= THINK_IDLE_NUDGE and not seen)
    return {"nudge": nudge, "nudge_message": THINK_IDLE_MSG if nudge else "",
            "idle": (not seen),
            "verdict": "THINK_IDLE" if (not seen and thinks >= THINK_IDLE_NUDGE) else "OK"}


def _tool_ledger_append(path, kind, payload=None):
    ledger = HashLedger(path=str(path))
    h = ledger.append(str(kind), payload or {})
    return {"ok": True, "seq": len(ledger._entries), "hash": h}


def _tool_ledger_verify(path):
    ledger = HashLedger(path=str(path))
    ok = ledger.verify()
    return {"ok": ok, "entries": len(ledger._entries),
            "verdict": "INTACT" if ok else "TAMPERED"}


def _tool_parse_action(text, tool_names=None):
    return parse_action(str(text), list(tool_names) if tool_names else None)


TOOLS_META = {
    "guibiao_verify_products": {
        "desc": "产物机验：核验判据定义的产物是否真实落盘且内容含指定特征。缺项/不符即拦截。判据 specs 每项 = {path, contains?}。",
        "schema": {
            "type": "object",
            "properties": {
                "specs": {"type": "array", "items": {"type": "object"},
                          "description": "产物判据列表，每项 {\"path\": 相对路径, \"contains\": 可选内容特征}"},
                "workspace": {"type": "string", "description": "工作区根目录"},
            },
            "required": ["specs", "workspace"],
        },
        "fn": _tool_verify_products,
    },
    "guibiao_fake_done_check": {
        "desc": "假完成兜底：零工具调用且答复含代码围栏 → 不判完成，降级回喂纠偏。",
        "schema": {
            "type": "object",
            "properties": {
                "tool_seen": {"type": "boolean", "description": "本轮是否见过真实工具调用"},
                "answer": {"type": "string", "description": "模型最终答复文本"},
            },
            "required": ["tool_seen", "answer"],
        },
        "fn": _tool_fake_done_check,
    },
    "guibiao_think_idle_eval": {
        "desc": "思考空转判定：连续多步仅思考未调用工具 → 返回纠偏话术；全程零工具 → 定性思考空转。",
        "schema": {
            "type": "object",
            "properties": {
                "consecutive_thinks": {"type": "integer", "description": "连续 think 步数"},
                "tool_seen": {"type": "boolean", "description": "全程是否出现过真实工具调用"},
            },
            "required": ["consecutive_thinks", "tool_seen"],
        },
        "fn": _tool_think_idle_eval,
    },
    "guibiao_ledger_append": {
        "desc": "哈希链台账追加：append-only SHA-256 记账，返回本条哈希。",
        "schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "台账文件路径（JSON Lines）"},
                "kind": {"type": "string", "description": "事件种类"},
                "payload": {"type": "object", "description": "事件载荷"},
            },
            "required": ["path", "kind"],
        },
        "fn": _tool_ledger_append,
    },
    "guibiao_ledger_verify": {
        "desc": "哈希链台账校验：逐条重算哈希，任何静默改写即断链。",
        "schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "台账文件路径"}},
            "required": ["path"],
        },
        "fn": _tool_ledger_verify,
    },
    "guibiao_parse_action": {
        "desc": "宽容动作解析：从围栏/平衡对象/伪动作中识别工具调用，宁漏勿错降级。",
        "schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "模型输出文本"},
                "tool_names": {"type": "array", "items": {"type": "string"},
                               "description": "已知工具名列表（可选）"},
            },
            "required": ["text"],
        },
        "fn": _tool_parse_action,
    },
}

DISPATCH = {name: meta["fn"] for name, meta in TOOLS_META.items()}


def _reply(req_id, result):
    return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result}, ensure_ascii=False)


def _error(req_id, code, message):
    return json.dumps({"jsonrpc": "2.0", "id": req_id,
                       "error": {"code": code, "message": message}}, ensure_ascii=False)


def handle(req: dict) -> str:
    method = req.get("method", "")
    req_id = req.get("id")
    if method == "initialize":
        return _reply(req_id, {
            "protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        })
    if method == "tools/list":
        return _reply(req_id, {"tools": [
            {"name": n, "description": m["desc"], "inputSchema": m["schema"]}
            for n, m in TOOLS_META.items()
        ]})
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name")
        if name not in DISPATCH:
            return _error(req_id, -32602, "unknown tool: %s" % name)
        try:
            out = DISPATCH[name](**params.get("arguments", {}))
        except TypeError as exc:
            return _error(req_id, -32602, str(exc))
        except Exception as exc:  # noqa: BLE001 — 工具层错误如实回传
            return _reply(req_id, {"content": [{"type": "text",
                                                "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}],
                                   "isError": True})
        return _reply(req_id, {"content": [{"type": "text",
                                            "text": json.dumps(out, ensure_ascii=False)}]})
    if method == "ping":
        return _reply(req_id, {})
    return _error(req_id, -32601, "method not found: %s" % method)


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(_error(None, -32700, "parse error") + "\n")
            continue
        out = handle(req)
        if out:
            sys.stdout.write(out + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
