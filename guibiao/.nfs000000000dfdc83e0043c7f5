# -*- coding: utf-8 -*-
"""哈希链台账（圭表第四件）：append-only SHA-256 记账，篡改即断链。

每条记录 = 序号 + 时间戳 + 事件种类 + 载荷 + 前驱哈希 + 本条哈希。
本条哈希 = SHA-256(前驱哈希 + 序号 + 时间戳 + 种类 + 载荷规范化序列化)。
verify() 逐条重算，任何静默改写都会断链。
"""
import hashlib
import json
import os
import time


class HashLedger(object):
    """追加式哈希链台账。支持内存态与文件持久化（JSON Lines）。"""

    def __init__(self, path=None):
        self._path = path
        self._entries = []
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self._entries.append(json.loads(line))

    @staticmethod
    def _entry_hash(prev_hash, seq, ts, kind, payload):
        raw = json.dumps(
            {"prev": prev_hash, "seq": seq, "ts": ts,
             "kind": kind, "payload": payload},
            sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def append(self, kind, payload=None):
        """追加一条事件。返回本条哈希。"""
        prev = self._entries[-1]["hash"] if self._entries else "GENESIS"
        seq = len(self._entries) + 1
        ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        h = self._entry_hash(prev, seq, ts, kind, payload or {})
        entry = {"seq": seq, "ts": ts, "kind": kind,
                 "payload": payload or {}, "prev": prev, "hash": h}
        self._entries.append(entry)
        if self._path:
            with open(self._path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return h

    def verify(self):
        """逐条重算哈希链。全链一致返回 True。"""
        prev = "GENESIS"
        for i, e in enumerate(self._entries):
            expect = self._entry_hash(
                prev, e.get("seq", i + 1), e.get("ts", ""),
                e.get("kind", ""), e.get("payload", {}))
            if e.get("hash") != expect or e.get("prev") != prev:
                return False
            prev = e["hash"]
        return True

    def kinds(self):
        """已入账事件种类集合。"""
        return {e.get("kind") for e in self._entries}

    def __len__(self):
        return len(self._entries)
