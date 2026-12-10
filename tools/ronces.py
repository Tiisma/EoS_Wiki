"""Generate the bramble background tile (theme/assets/svg/sombreterre/ronces.svg).

Two families of diagonal stems form a lattice. Every wobble and thorn is a function of
the position along the line with a period that divides the tile, so tiles join without seams.
"""
import math
import sys

T = 260                     # tile size
R2 = math.sqrt(2)
SPAN = T / R2               # shift of the line parameter when moving one tile
P = SPAN / 2                # wobble period
STEM, THORN = "#450f16", "#551218"  # 30 % darker than the first draft

def wobble(p, phase):
    return 0.0  # straight stems, like the original lattice
    w = 2 * math.pi * p / P
    return 6.5 * math.sin(w + phase) + 2.2 * math.sin(2 * w + 1.3 + phase) + 1.2 * math.sin(3 * w + 2.1 * phase)

def slope(p, phase):
    return 0.0
    w = 2 * math.pi * p / P
    k = 2 * math.pi / P
    return 6.5 * k * math.cos(w + phase) + 4.4 * k * math.cos(2 * w + 1.3 + phase) + 3.6 * k * math.cos(3 * w + 2.1 * phase)

def lines():
    # (direction, normal, base(c, q)) for "/" and "\" families
    for c in range(-2 * T, 3 * T + 1, T // 2):
        phase = math.pi * ((c // (T // 2)) % 2)
        yield (1 / R2, -1 / R2), (1 / R2, 1 / R2), (lambda q, c=c: ((c + q) / 2, (c - q) / 2)), phase, 0.0
        yield (1 / R2, 1 / R2), (1 / R2, -1 / R2), (lambda q, c=c: ((q - c) / 2, (q + c) / 2)), phase + 0.7, P / 6

def main(out):
    stems, thorns, vines = [], [], []
    qmax = 3 * T
    for (dx, dy), (nx, ny), base, phase, shift in lines():
        pts = []
        q = -qmax
        while q <= qmax:
            p = q / R2
            bx, by = base(q)
            d = wobble(p, phase)
            pts.append((bx + d * nx, by + d * ny))
            q += 4
        vis = [(x, y) for x, y in pts if -30 <= x <= T + 30 and -30 <= y <= T + 30]
        if len(vis) < 2:
            continue
        stems.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in vis))
        # A thinner shoot twines around the main stem.
        tw = []
        q = -qmax
        while q <= qmax:
            p = q / R2
            bx, by = base(q)
            d = wobble(p, phase) + 4.5 * math.sin(2 * math.pi * p / (P / 2) + phase)
            x, y = bx + d * nx, by + d * ny
            if -30 <= x <= T + 30 and -30 <= y <= T + 30:
                tw.append((x, y))
            q += 3
        if False and len(tw) > 1:
            vines.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in tw))
        # Thorns: six per tile span, alternating sides, hooked back along the stem.
        for j in range(-40, 41):
            p = j * SPAN / 6 + shift
            q = p * R2
            bx, by = base(q)
            d = wobble(p, phase)
            sx, sy = bx + d * nx, by + d * ny
            if not (-20 <= sx <= T + 20 and -20 <= sy <= T + 20):
                continue
            s = slope(p, phase)
            tx, ty = dx + s * nx, dy + s * ny
            norm = math.hypot(tx, ty)
            tx, ty = tx / norm, ty / norm
            side = 1 if j % 2 == 0 else -1
            ox, oy = -ty * side, tx * side
            size = 9.0 if j % 3 else 12.0
            b1 = (sx - tx * 4.2, sy - ty * 4.2)
            b2 = (sx + tx * 4.2, sy + ty * 4.2)
            tip = (sx + ox * size - tx * 6.0, sy + oy * size - ty * 6.0)
            ctrl = (sx + ox * size * .45 + tx * 1.2, sy + oy * size * .45 + ty * 1.2)
            thorns.append(f"M{b1[0]:.1f} {b1[1]:.1f} Q{ctrl[0]:.1f} {ctrl[1]:.1f} {tip[0]:.1f} {tip[1]:.1f} L{b2[0]:.1f} {b2[1]:.1f}Z")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{T}" height="{T}" viewBox="0 0 {T} {T}">\n'
           f'<path d="{" ".join(stems)}" fill="none" stroke="{STEM}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>\n'
           f'<path d="{"".join(thorns)}" fill="{THORN}" opacity=".9"/>\n</svg>\n')
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(len(stems), "stems,", len(vines), "vines,", len(thorns), "thorns ->", out)

if __name__ == "__main__":
    main(sys.argv[1])
