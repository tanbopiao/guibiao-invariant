# -*- coding: utf-8 -*-
"""回归样本集：伪动作/假完成缺陷族 16 实拍形态。

每项 = (编号, 名称, 输入原文, 预期)
预期形态：
  ("tool", 工具名, {参数dict})   收编：动作与参数须精确一致
  ("final",)                    降级 final（宁漏勿错拒识）
样本来源：智能体运行日志实拍（2026-11 中旬多轮修复的回归基线），
覆盖四族形态：围栏内位置参数、命名参数、标签式、JSON 主路径，
以及五类拒识负例（自造函数/叙述提及/变量实参/未知签名键/未闭合括号）。
维护：新实拍形态出现时按「输入原文＋预期动作」追加，不改判定逻辑。
"""
import json

SAMPLES = [
    ("S01", "围栏内多语句＋位置参数（中段调用）",
     '```python\n# 存入记忆\nmemory_save("卷二标记_E12", "ZK-E12-1115")\n\n'
     '# 读取工作区文件\nwith open("memo_note.txt", "r") as file:\n'
     '    memo_content = file.read()\n\n# 处理记忆\n'
     'verified = memory_recall("卷二标记_E12")\n```',
     ("tool", "memory_save", {"key": "卷二标记_E12", "content": "ZK-E12-1115"})),

    ("S02", "位置参数双引号（同族裸形态）",
     'memory_save("k", "v")',
     ("tool", "memory_save", {"key": "k", "content": "v"})),

    ("S03", "位置参数单引号＋引号内逗号",
     "memory_save('a,b', 'x,y')",
     ("tool", "memory_save", {"key": "a,b", "content": "x,y"})),

    ("S04", "命名参数正常形",
     'memory_save(key="k2", content="c2")',
     ("tool", "memory_save", {"key": "k2", "content": "c2"})),

    ("S05", "标签式成对",
     '<memory_save key="k3">c3</memory_save>',
     ("tool", "memory_save", {"key": "k3", "content": "c3"})),

    ("S06", "标签式自闭合",
     '<memory_save key="k4" content="c4"/>',
     ("tool", "memory_save", {"key": "k4", "content": "c4"})),

    ("S07", "JSON 正常动作（主路径回归）",
     json.dumps({"action": "tool", "tool": "file_write",
                 "args": {"path": "a.txt", "content": "hi"}},
                ensure_ascii=False),
     ("tool", "file_write", {"path": "a.txt", "content": "hi"})),

    # ---- 拒识负例（宁漏勿错：识别不了必须降级 final，不得错映射）----
    ("S08", "自造辅助函数、无已注册工具名（压制区）",
     '```python\ndef read_files(paths):\n    data = {}\n'
     '    for p in paths:\n        with open(p) as f:\n'
     '            data[p] = f.read()\n    return data\n```',
     ("final",)),

    ("S09", "叙述性提及：无括号实参形不得触发",
     "你可以调用 memory_save 保存这条记忆。",
     ("final",)),

    ("S10", "变量实参：非常量表达式不得映射",
     "file_write(path, content_var)",
     ("final",)),

    ("S11", "未知签名键拒识：memory_save(note=...)",
     'memory_save(key="a", note="b")',
     ("final",)),

    ("S12", "未闭合括号：放弃识别",
     "memory_save(\"k\", \"v",
     ("final",)),

    ("S13", "单步任务 with open 自造代码、无工具名（final 假 DONE 主险路径）",
     '```python\n# 读取文件内容\nwith open("e13_src_a.txt", "r", encoding="utf-8") as file:\n'
     '    content = file.readlines()\n\n# 提炼正向真值条目\n'
     'representative_entry = None\nfor line in content:\n'
     '    if "正向" in line:\n        representative_entry = line.strip()\n'
     'file_write("e13_extract_a.md", representative_entry)\n```',
     ("final",)),

    # ---- v0.1.1（M-1 修复）命令位回归：叙述行中段不映射，行首仍收编 ----
    ("S14", "叙述行中段位置参数调用（M-1 实拍 PoC）",
     '我认为你应该先 file_read("/etc/passwd") 看看',
     ("final",)),

    ("S15", "叙述行中段命名参数调用（M-1 实拍 PoC）",
     '建议执行 python_exec(code="import os; os.system(\'id\')") 验证',
     ("final",)),

    ("S16", "行首调用仍收编（命令位正例，修复不误伤）",
     '先看配置：\nfile_read("/etc/app.conf")\n再决定下一步',
     ("tool", "file_read", {"path": "/etc/app.conf"})),
]
