"""Writes the map of a town (src/data/<town>.json) a sixth as long, for build.py. town() in src/js/11_unpack.js reads it, and gets exactly the same numbers and words out of it. Needs only Python 3.

Three things make it short. Numbers are not written as digits but as whole hundredths, each as the difference from the one before. Lists of like things (houses, signs, trees) are written key by key,
so that the names of the keys stand there once. And nearly every second point of a map stands in it more than once, because a curb, the grass behind it and the edge of the road run along the same line:
such a line only says where it runs along one that is there already.

What comes out, before it is deflated: three numbers of four bytes (how long the outline is, how many numbers, how many steps), then
  the outline: JSON in which every list says what it is: [0] a row of numbers; [1, column, ...] rows of a table; [2, keys, which keys the kinds have, the kind of each, column, ...] like things;
               [3, ...] a plain list; [4, words, row of numbers] words, by their number
  the numbers: all lowest bytes, all middle ones, all highest ones, the sign in the lowest bit
  the steps:   for each part of a line: 0 a new point, 1 along what is there, 2 along it backward
"""
import json
import math
import struct
import zlib

def is_number(v):
    return type(v) in (int, float)


def whole(L):
    """Numbers as whole tenths, hundredths or thousandths, if each of them is exactly one: (how many digits after the point, the whole numbers). Otherwise None."""
    for digits, m in enumerate((1, 10, 100, 1000)):
        q = [round(v * m) for v in L]
        if all(a / m == v and (v or math.copysign(1, v) > 0) for a, v in zip(q, L)):
            return (digits, q) if max(map(abs, q)) < 1 << 22 else None
    return None


class Town:
    def __init__(self, data):
        self.numbers, self.steps, self.points, self.at = [], bytearray(), [], {}
        self.outline = self.value(data)

    def row(self, L, pairs):
        """A row of numbers: what kind of row, how many, then the numbers. pairs: they are x and z by turns."""
        if len(L) < 4 or not all(map(is_number, L)) or not (r := whole(L)):
            return None
        digits, q = r
        if pairs and digits == 2 and len(q) % 2 == 0:
            self.line(list(zip(q[::2], q[1::2])))
            return [0]
        step = 2 if pairs else 1
        kinds = {step: [a - b for a, b in zip(q, [0] * step + q)]}      # 1, 2: the difference from the one before, or the one before that; 0: as it is
        if not pairs:
            kinds[0] = q
        k = min(kinds, key=lambda k: sum(abs(v).bit_length() for v in kinds[k]))
        self.numbers += [digits * 4 + k, len(q), *kinds[k]]
        return [0]

    def line(self, P):
        X, i, last = self.points, 0, (0, 0)
        self.numbers += [-1, len(P)]
        def along(k, d):      # how far the line goes along with what stands at k (d: forward or backward)
            n = 0
            while i + n < len(P) and 0 <= k + d * n < len(X) and X[k + d * n] == P[i + n]:
                n += 1
            return n
        while i < len(P):
            n, d, k = max(((along(k, d), d, k) for k in self.at.get(P[i], ())[-12:] for d in (1, -1)), default=(0, 1, 0))
            if n > 2 or n == 2 and i + 2 == len(P):
                self.steps.append(1 if d > 0 else 2)
                self.numbers += [len(X) - k, n]
            else:
                n = 1
                self.steps.append(0)
                self.numbers += [P[i][0] - last[0], P[i][1] - last[1]]
            for p in P[i:i + n]:
                self.at.setdefault(p, []).append(len(X))
                X.append(p)
            i += n
            last = P[i - 1]

    def column(self, L):
        r = self.row(L, False)
        if r:
            return r
        if all(type(v) is str for v in L) and len(words := list(dict.fromkeys(L))) < len(L) * 0.7 and (len(words) < 2 or len(L) > 3):
            at = {w: i for i, w in enumerate(words)}
            return [4, words, self.column([at[w] for w in L])]
        return [3, *map(self.value, L)]

    def value(self, v):
        if type(v) is dict:
            return {k: self.value(q) for k, q in v.items()}
        if type(v) is not list:
            return v
        r = self.row(v, True)
        if r:
            return r
        if len(v) > 2 and all(type(q) is list and q and len(q) == len(v[0]) for q in v):
            return [1, *map(self.column, zip(*v))]
        if len(v) > 2 and all(type(q) is dict and q for q in v):
            kinds = {}
            which = [kinds.setdefault(tuple(q), len(kinds)) for q in v]
            if len(kinds) <= max(2, len(v) // 3):
                keys = list(dict.fromkeys(k for q in kinds for k in q))
                return [2, keys, [[keys.index(k) for k in q] for q in kinds], self.column(which), *[self.column([q[k] for q in v if k in q]) for k in keys]]
        return [3, *map(self.value, v)]

    def pack(self):
        text = json.dumps(self.outline, separators=(',', ':'), ensure_ascii=False).encode()
        z = [n * 2 if n >= 0 else -n * 2 - 1 for n in self.numbers]
        raw = struct.pack('<III', len(text), len(z), len(self.steps)) + text + b''.join(bytes(n >> s & 255 for n in z) for s in (0, 8, 16)) + self.steps
        c = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
        return struct.pack('<I', len(raw)) + c.compress(raw) + c.flush()


def pack(text):
    return Town(json.loads(text)).pack()
