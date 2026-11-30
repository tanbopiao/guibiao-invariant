# -*- coding: utf-8 -*-
"""宽容动作解析（圭表第五件）：围栏 → 平衡对象 → 伪动作识别 → 宁漏勿错降级。

约定模型输出 JSON 动作，但真实模型偶发夹带代码围栏、说明文字，
或用函数调用式/标签式「伪动作」表达工具意图。解析优先级：

  1. 剥代码围栏后直接 JSON 解析（主路径）；
  2. prose 中取首个配平的 {...}（非空且含 action 键）；
  3. 伪动作识别：函数调用式（位置参数按签名槽位映射，仅常量字面量）
     与标签式（成对/自闭合/未闭合），识别为已注册工具即映射 tool——
     v0.1.1（M-1 修复）起仅认命令位（文本开头或行首），
     叙述行中段的调用式写法一律不映射；
  4. 识别不了降级 final——宁漏勿错，不产生错误映射。

未知签名键即拒识（如 note= 不在签名内），防参数注入。
"""
import json
import re

# 默认工具签名表（位置参数按槽位映射）；可按需替换
TOOL_SIGNATURES = {
    "python_exec": ("code",),
    "file_write": ("path", "content"),
    "file_read": ("path",),
    "web_search": ("query",),
    "memory_save": ("key", "content"),
    "memory_recall": ("query",),
    "memory_forget": ("key",),
}

_LIT_RE = re.compile(r"""^(['"])(.*?)\1$""", re.S)


def parse_action(text, tool_names=None, signatures=None):
    """宽容解析模型动作。tool_names 缺省用签名表全部工具名。"""
    sigs = signatures if signatures is not None else TOOL_SIGNATURES
    names = tool_names if tool_names is not None else sorted(sigs)
    t = str(text).strip()
    t = re.sub(r"^```(?:\w+)?\s*|\s*```$", "", t, flags=re.M).strip()
    try:
        return json.loads(t)
    except (ValueError, TypeError):
        m = _balanced_json_object(t)
        if m is not None:
            try:
                obj = json.loads(m)
                # 通用化收紧：平衡对象须非空且含 action 键，防空 dict 截胡
                if isinstance(obj, dict) and obj and "action" in obj:
                    return obj
            except (ValueError, TypeError):
                pass
        p = _pseudo_tool_action(t, names, sigs)
        if p is not None:
            return p
        return {"action": "final", "answer": text}


def _balanced_parens(t, start):
    """start 指向 '(' 后首字符；返回 (配平实参体, 右括号后下标) 或 (None, -1)。"""
    depth, in_str, esc = 1, False, False
    for i in range(start, len(t)):
        c = t[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = False
            continue
        if c in "\"'":
            in_str = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return t[start:i], i + 1
    return None, -1


def _split_top_commas(body):
    """顶层逗号切分（引号内逗号不计）。"""
    parts, buf, depth, in_str, esc = [], [], 0, False, False
    for c in body:
        if in_str:
            buf.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = False
            continue
        if c in "\"'":
            in_str = c
            buf.append(c)
        elif c == "(":
            depth += 1
            buf.append(c)
        elif c == ")":
            depth -= 1
            buf.append(c)
        elif c == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(c)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _at_command_position(t, idx):
    """v0.1.1（M-1 修复）：伪动作只认命令位——文本开头，或前置换行后仅空白。
    叙述行中段出现的函数调用式/标签式写法一律不映射（宁漏勿错），
    杜绝「我认为你应该先 file_read(...) 看看」被误映射为真实工具动作。"""
    head = t[:idx]
    return head.strip() == "" or head.rsplit("\n", 1)[-1].strip() == ""


def _pseudo_tool_action(text, tool_names, sigs):
    """伪动作识别：标签式（成对/自闭合/未闭合）与函数调用式。
    v0.1.1（M-1 修复）：全部形态仅认命令位（文本开头或行首）。"""
    t = str(text)
    names = "|".join(sorted(tool_names, key=len, reverse=True))
    # 标签式：成对 / 自闭合
    for m in re.finditer(r"<\s*(%s)\b([^>]*?)(?:/>|>(.*?)</\s*\1\s*>)" % names,
                         t, flags=re.S):
        if not _at_command_position(t, m.start()):
            continue
        name, attrs, body = m.group(1), m.group(2) or "", m.group(3) or ""
        pairs = (re.findall(r'(\w+)\s*=\s*"([^"]*)"', attrs)
                 + re.findall(r"(\w+)\s*=\s*'([^']*)'", attrs))
        if body.strip():
            pairs.append(("content", body.strip()))
        if pairs:
            return {"action": "tool", "tool": name, "args": dict(pairs)}
    # 标签式：未闭合的开标签（至少一个属性才认）
    for m in re.finditer(r"<\s*(%s)\b([^>]*?)>\s*$" % names, t, flags=re.S):
        if not _at_command_position(t, m.start()):
            continue
        name, attrs = m.group(1), m.group(2) or ""
        pairs = (re.findall(r'(\w+)\s*=\s*"([^"]*)"', attrs)
                 + re.findall(r"(\w+)\s*=\s*'([^']*)'", attrs))
        if pairs:
            return {"action": "tool", "tool": name, "args": dict(pairs)}
    # 函数调用式：命令位扫描 + 配平括号 + 命名优先 / 位置映射兜底
    for m in re.finditer(r"\b(%s)\s*\(" % names, t):
        if not _at_command_position(t, m.start()):
            continue
        name = m.group(1)
        body, _end = _balanced_parens(t, m.end())
        if body is None:
            continue
        sig = sigs.get(name, ())
        pairs = (re.findall(r'(\w+)\s*=\s*"([^"]*)"', body)
                 + re.findall(r"(\w+)\s*=\s*'([^']*)'", body))
        if pairs and all(k in sig for k, _v in pairs):
            return {"action": "tool", "tool": name, "args": dict(pairs)}
        parts = _split_top_commas(body)
        if (parts and len(parts) <= len(sig)
                and all(_LIT_RE.match(p) for p in parts)):
            vals = [_LIT_RE.match(p).group(2) for p in parts]
            return {"action": "tool", "tool": name,
                    "args": dict(zip(sig, vals))}
    return None


def _balanced_json_object(text):
    """从 prose 中取首个配平的 {...}（引号内花括号不计）。"""
    start = text.find("{")
    if start < 0:
        return None
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
    return None
