#!/usr/bin/env python3
"""QR (versão 3, nível M, modo byte) -> assets/qr-deck.svg. Só stdlib.
Uso: python3 tools/make_qr.py [url]   (padrão: https://gdantas.com.br/talks/sre-day-2026)
Módulos escuros #09080d num tile claro #f4f2f8 (leitores de QR precisam de escuro-sobre-claro)."""
import sys
from pathlib import Path

URL = sys.argv[1] if len(sys.argv) > 1 else "https://gdantas.com.br/talks/sre-day-2026"
N, DATA_CW, EC_CW = 29, 44, 26  # v3-M: 1 bloco


def rs_gen(deg):
    exp, log = [0] * 512, [0] * 256
    x = 1
    for i in range(255):
        exp[i], log[x] = x, i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    mul = lambda a, b: 0 if not a or not b else exp[log[a] + log[b]]
    g = [1]
    for i in range(deg):
        g = [a ^ mul(b, exp[i]) for a, b in zip(g + [0], [0] + g)]
    return g, mul


def codewords(url):
    b = url.encode()
    assert len(b) <= 42, "v3-M cabe 42 bytes"
    bits = "0100" + f"{len(b):08b}" + "".join(f"{c:08b}" for c in b)
    bits += "0000"
    bits += "0" * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pad = [0xEC, 0x11]
    while len(data) < DATA_CW:
        data.append(pad[(len(data) - len(bits) // 8) % 2])
    g, mul = rs_gen(EC_CW)
    rem = [0] * EC_CW
    for d in data:
        f = d ^ rem[0]
        rem = rem[1:] + [0]
        rem = [r ^ mul(gc, f) for r, gc in zip(rem, g[1:])]
    return data + rem


def build(url):
    m = [[False] * N for _ in range(N)]
    fn = [[False] * N for _ in range(N)]

    def put(x, y, v):
        m[y][x] = v
        fn[y][x] = True

    for cx, cy in ((3, 3), (N - 4, 3), (3, N - 4)):  # finders + separadores
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < N and 0 <= y < N:
                    d = max(abs(dx), abs(dy))
                    put(x, y, d not in (2, 4))
    for i in range(8, N - 8):  # timing (entre os finders)
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    for dy in range(-2, 3):  # alinhamento (22,22)
        for dx in range(-2, 3):
            put(22 + dx, 22 + dy, max(abs(dx), abs(dy)) != 1)
    for i in range(15):  # reserva formato
        for x, y in ((8, i if i < 6 else i + 1) if i < 8 else (8, N - 15 + i),):
            fn[y][x] = True
    for i in range(9):
        fn[8][i] = fn[i][8] = True
    for i in range(8):
        fn[8][N - 1 - i] = fn[N - 1 - i][8] = True
    put(8, N - 8, True)

    cw = codewords(url)
    bits = [(c >> (7 - k)) & 1 for c in cw for k in range(8)]
    i = 0
    for right in range(N - 1, 0, -2):
        if right == 6:
            right = 5
        for vert in range(N):
            for j in (0, 1):
                x = right - j
                y = N - 1 - vert if ((right + 1) & 2) == 0 else vert
                if not fn[y][x] and i < len(bits):
                    m[y][x] = bool(bits[i])
                    i += 1

    masks = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
             lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
             lambda x, y: (x * y) % 2 + (x * y) % 3 == 0, lambda x, y: ((x * y) % 2 + (x * y) % 3) % 2 == 0,
             lambda x, y: ((x + y) % 2 + (x * y) % 3) % 2 == 0]

    def with_mask(k):
        g = [row[:] for row in m]
        for y in range(N):
            for x in range(N):
                if not fn[y][x] and masks[k](x, y):
                    g[y][x] = not g[y][x]
        d = k  # formato: nível M = 00
        r = d
        for _ in range(10):
            r = (r << 1) ^ ((r >> 9) * 0x537)
        f = ((d << 10) | r) ^ 0x5412
        bit = lambda n: bool((f >> n) & 1)
        for n in range(6):
            g[n][8] = bit(n)
        g[7][8], g[8][8], g[8][7] = bit(6), bit(7), bit(8)
        for n in range(9, 15):
            g[8][14 - n] = bit(n)
        for n in range(8):
            g[8][N - 1 - n] = bit(n)
        for n in range(8, 15):
            g[N - 15 + n][8] = bit(n)
        g[N - 8][8] = True
        return g

    def penalty(g):
        p = 0
        for rows in (g, [list(c) for c in zip(*g)]):
            for row in rows:
                run = 1
                for a, b in zip(row, row[1:]):
                    run = run + 1 if a == b else 1
                    p += 3 if run == 5 else (1 if run > 5 else 0)
        for y in range(N - 1):
            for x in range(N - 1):
                if g[y][x] == g[y][x + 1] == g[y + 1][x] == g[y + 1][x + 1]:
                    p += 3
        dark = sum(map(sum, g)) * 100 // (N * N)
        return p + abs(dark - 50) // 5 * 10

    return min((with_mask(k) for k in range(8)), key=penalty)


def svg(g, quiet=3):
    s = N + quiet * 2
    d = []
    for y, row in enumerate(g):
        x = 0
        while x < N:
            if row[x]:
                w = 1
                while x + w < N and row[x + w]:
                    w += 1
                d.append(f"M{x + quiet} {y + quiet}h{w}v1h-{w}z")
                x += w
            else:
                x += 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" shape-rendering="crispEdges">'
            f'<rect width="{s}" height="{s}" rx="1.2" fill="#f4f2f8"/><path fill="#09080d" d="{"".join(d)}"/></svg>\n')


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "assets" / "qr-deck.svg"
    out.write_text(svg(build(URL)), encoding="utf-8")
    print("ok", out, URL)
