"""Byte BPE with a lossless UTF-8 base."""
from collections import Counter


def merge(ids, pair, token):
    result = []
    i = 0
    while i < len(ids):
        if ids[i:i+2] == pair:
            result.append(token)
            i += 2
        else:
            result.append(ids[i])
            i += 1
    return result


class BPE:
    def __init__(self, pairs=()):
        self.pairs = list(pairs)
        self.table = [bytes([i]) for i in range(256)]
        for a, b in pairs:
            self.table.append(self.table[a]+self.table[b])

    @classmethod
    def fit(cls, texts, count=32, prefix=()):
        base = cls(prefix)
        rows = [base.encode(t) for t in texts]
        pairs = list(prefix)
        for i in range(count):
            freq = Counter(p for r in rows for p in zip(r, r[1:]))
            if not freq or max(freq.values()) < 2:
                break
            pair = list(max(freq, key=freq.get))
            pairs.append(pair)
            rows = [merge(r, pair, 255+len(pairs)) for r in rows]
        return cls(pairs)

    def encode(self, text):
        ids = list(text.encode())
        for i, pair in enumerate(self.pairs):
            ids = merge(ids, pair, 256+i)
        return ids

    def decode(self, ids):
        return b"".join(self.table[i] for i in ids).decode(errors="replace")
