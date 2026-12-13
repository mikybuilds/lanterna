"""QR codes, without another library: for the phone app's pairing link (phoneapp.py), drawn by the window and the
terminal. Byte mode, error correction level M, versions 1 to 10 (up to 213 bytes: a link with a code is about 60).
Follows ISO/IEC 18004 the way most small encoders do (the steps are those of Project Nayuki's QR Code generator)."""
from __future__ import annotations

# level M, versions 1..10 (index 0 unused)
_ECC = [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26]           # error correction codewords in each block
_BLOCKS = [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5]                  # blocks
_FORMAT_M = 0                                               # level M in the format bits
MAX_VERSION = 10


def _raw_modules(ver: int) -> int:
    n = (16 * ver + 128) * ver + 64
    if ver >= 2:
        align = ver // 7 + 2
        n -= (25 * align - 10) * align - 55
        if ver >= 7:
            n -= 36
    return n


def _data_codewords(ver: int) -> int:
    return _raw_modules(ver) // 8 - _ECC[ver] * _BLOCKS[ver]


def _gf_mul(x: int, y: int) -> int:
    z = 0
    for i in range(7, -1, -1):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _rs_divisor(degree: int) -> list[int]:
    out = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            out[j] = _gf_mul(out[j], root)
            if j + 1 < degree:
                out[j] ^= out[j + 1]
        root = _gf_mul(root, 2)
    return out


def _rs_remainder(data: list[int], divisor: list[int]) -> list[int]:
    out = [0] * len(divisor)
    for b in data:
        factor = b ^ out.pop(0)
        out.append(0)
        for i, coef in enumerate(divisor):
            out[i] ^= _gf_mul(coef, factor)
    return out


def _alignment(ver: int) -> list[int]:
    if ver == 1:
        return []
    align, size = ver // 7 + 2, ver * 4 + 17
    step = (ver * 8 + align * 3 + 5) // (align * 4 - 4) * 2
    return [6] + sorted(size - 7 - i * step for i in range(align - 1))


def _bits(text: str) -> tuple[int, list[int]]:
    data = text.encode("utf-8")
    for ver in range(1, MAX_VERSION + 1):
        count = 8 if ver <= 9 else 16
        if 4 + count + 8 * len(data) <= _data_codewords(ver) * 8:
            break
    else:
        raise ValueError("too long for a QR code here")
    bits: list[int] = []

    def put(v: int, n: int) -> None:
        bits.extend((v >> i) & 1 for i in range(n - 1, -1, -1))
    put(0b0100, 4)
    put(len(data), count)
    for b in data:
        put(b, 8)
    room = _data_codewords(ver) * 8
    put(0, min(4, room - len(bits)))
    put(0, -len(bits) % 8)
    words = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0xEC
    while len(words) < _data_codewords(ver):
        words.append(pad)
        pad ^= 0xEC ^ 0x11
    return ver, words


def _interleave(ver: int, data: list[int]) -> list[int]:
    blocks_n, ecc_n = _BLOCKS[ver], _ECC[ver]
    raw = _raw_modules(ver) // 8
    short_n, short_len = blocks_n - raw % blocks_n, raw // blocks_n
    div = _rs_divisor(ecc_n)
    blocks, k = [], 0
    for i in range(blocks_n):
        dat = data[k:k + short_len - ecc_n + (0 if i < short_n else 1)]
        k += len(dat)
        ecc = _rs_remainder(dat, div)
        if i < short_n:
            dat = dat + [0]
        blocks.append(dat + ecc)
    out = []
    for i in range(len(blocks[0])):
        for j, b in enumerate(blocks):
            if i != short_len - ecc_n or j >= short_n:
                out.append(b[i])
    return out


_MASKS = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
          lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
          lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
          lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]


class _Grid:
    def __init__(self, ver: int):
        self.ver, self.size = ver, ver * 4 + 17
        self.m = [[False] * self.size for _ in range(self.size)]
        self.fn = [[False] * self.size for _ in range(self.size)]

    def set(self, x: int, y: int, dark: bool) -> None:
        self.m[y][x], self.fn[y][x] = dark, True

    def patterns(self) -> None:
        n = self.size
        for i in range(n):
            self.set(6, i, i % 2 == 0)
            self.set(i, 6, i % 2 == 0)
        for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < n and 0 <= y < n:
                        self.set(x, y, max(abs(dx), abs(dy)) not in (2, 4))
        pos = _alignment(self.ver)
        last = len(pos) - 1
        for i, ay in enumerate(pos):
            for j, ax in enumerate(pos):
                if (i, j) in ((0, 0), (0, last), (last, 0)):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self.set(ax + dx, ay + dy, max(abs(dx), abs(dy)) != 1)
        self.format(0)
        if self.ver >= 7:
            rem = self.ver
            for _ in range(12):
                rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
            bits = self.ver << 12 | rem
            for i in range(18):
                dark = (bits >> i) & 1 == 1
                a, b = n - 11 + i % 3, i // 3
                self.set(a, b, dark)
                self.set(b, a, dark)

    def format(self, mask: int) -> None:
        n, data = self.size, _FORMAT_M << 3 | mask
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        bits = (data << 10 | rem) ^ 0x5412

        def bit(i: int) -> bool:
            return (bits >> i) & 1 == 1
        for i in range(6):
            self.set(8, i, bit(i))
        self.set(8, 7, bit(6))
        self.set(8, 8, bit(7))
        self.set(7, 8, bit(8))
        for i in range(9, 15):
            self.set(14 - i, 8, bit(i))
        for i in range(8):
            self.set(n - 1 - i, 8, bit(i))
        for i in range(8, 15):
            self.set(8, n - 15 + i, bit(i))
        self.set(8, n - 8, True)

    def codewords(self, words: list[int]) -> None:
        n, i, right = self.size, 0, self.size - 1
        while right >= 1:
            if right == 6:
                right = 5
            for vert in range(n):
                for j in range(2):
                    x = right - j
                    y = n - 1 - vert if (right + 1) & 2 == 0 else vert
                    if not self.fn[y][x] and i < len(words) * 8:
                        self.m[y][x] = (words[i >> 3] >> (7 - (i & 7))) & 1 == 1
                        i += 1
            right -= 2

    def mask(self, k: int) -> None:
        f = _MASKS[k]
        for y in range(self.size):
            for x in range(self.size):
                if not self.fn[y][x] and f(x, y):
                    self.m[y][x] = not self.m[y][x]

    def penalty(self) -> int:
        n, m, score = self.size, self.m, 0
        lines = [row for row in m] + [[m[y][x] for y in range(n)] for x in range(n)]
        finder = [True, False, True, True, True, False, True]
        for line in lines:
            run, prev = 0, None
            for v in line:
                run = run + 1 if v == prev else 1
                prev = v
                if run == 5:
                    score += 3
                elif run > 5:
                    score += 1
            padded = [False] * 4 + line + [False] * 4
            for i in range(len(padded) - 6):
                if padded[i:i + 7] == finder and (not any(padded[max(0, i - 4):i]) or not any(padded[i + 7:i + 11])):
                    score += 40
        for y in range(n - 1):
            for x in range(n - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    score += 3
        dark = sum(sum(row) for row in m)
        score += (abs(dark * 20 - n * n * 10) + n * n - 1) // (n * n) * 10 - 10 if dark * 20 != n * n * 10 else 0
        return score


def matrix(text: str) -> list[list[bool]]:
    """The QR code of `text`: rows of modules, True is dark (without the light border around it)."""
    ver, words = _bits(text)
    g = _Grid(ver)
    g.patterns()
    g.codewords(_interleave(ver, words))
    best, best_score = 0, None
    for k in range(8):
        g.mask(k)
        g.format(k)
        s = g.penalty()
        if best_score is None or s < best_score:
            best, best_score = k, s
        g.mask(k)                     # the same mask again takes it off
    g.mask(best)
    g.format(best)
    return g.m


def rows(text: str) -> list[str]:
    """The same as text rows of 1 (dark) and 0 (light), for the window to draw."""
    return ["".join("1" if v else "0" for v in row) for row in matrix(text)]


def blocks(text: str, border: int = 2) -> str:
    """The code in half blocks for a terminal: one line of text is two rows of modules. Meant to be shown dark on
    light (black on white), with a light border of `border` modules."""
    m = matrix(text)
    n = len(m) + 2 * border

    def at(x: int, y: int) -> bool:
        x, y = x - border, y - border
        return 0 <= x < len(m) and 0 <= y < len(m) and m[y][x]
    out = []
    for y in range(0, n, 2):
        out.append("".join({(True, True): "█", (True, False): "▀", (False, True): "▄", (False, False): " "}
                           [(at(x, y), at(x, y + 1))] for x in range(n)))
    return "\n".join(out)


def svg(text: str, border: int = 4, size: int = 320) -> str:
    """The code as an SVG picture (black on white, a light border of `border` modules), for a QR in the chat."""
    m = matrix(text)
    n = len(m) + 2 * border
    path = "".join(f"M{x + border} {y + border}h1v1h-1z" for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="{size}" height="{size}" '
            f'shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="#fff"/>'
            f'<path fill="#000" d="{path}"/></svg>')
