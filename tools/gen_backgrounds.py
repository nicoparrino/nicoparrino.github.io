"""Draws the site backgrounds: sea, contour lines and woods.

Usage: python tools/gen_backgrounds.py [output folder]   (needs numpy)
Same code, same drawings: the output never changes between runs.
"""
import math
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "static/img"

# Marching squares: cell sides crossed by the contour, for each of the 16 corner cases.
# Sides: 0 top, 1 right, 2 bottom, 3 left.
CROSSINGS = [
    [], [(3, 2)], [(2, 1)], [(3, 1)], [(0, 1)], [(0, 1), (3, 2)], [(0, 2)], [(3, 0)],
    [(3, 0)], [(0, 2)], [(0, 3), (1, 2)], [(0, 1)], [(3, 1)], [(1, 2)], [(3, 2)], [],
]


def value_noise(x, y, seed):
    """Smooth random surface between 0 and 1."""
    def corner(i, j):
        t = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return t - np.floor(t)

    i, j = np.floor(x), np.floor(y)
    u, v = x - i, y - j
    su, sv = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)
    return a + (b - a) * su + (c - a) * sv + (a - b - c + d) * su * sv


def grid(width, height, step):
    return np.meshgrid(np.arange(0, width + step, step), np.arange(0, height + step, step))


def crossing(side, x, y, step, z, corners):
    """Point where the contour z crosses one side of the cell with top left corner x, y."""
    nw, ne, se, sw = corners
    if side == 0:
        return x + step * (z - nw) / (ne - nw), y
    if side == 1:
        return x + step, y + step * (z - ne) / (se - ne)
    if side == 2:
        return x + step * (z - sw) / (se - sw), y + step
    return x, y + step * (z - nw) / (sw - nw)


def isoline(field, z, step):
    """SVG path of the contour of `field` at height z."""
    nw, ne, se, sw = field[:-1, :-1], field[:-1, 1:], field[1:, 1:], field[1:, :-1]
    case = (nw > z) * 8 + (ne > z) * 4 + (se > z) * 2 + (sw > z) * 1
    path = []
    for j, i in zip(*np.nonzero((case > 0) & (case < 15))):
        cell = i * step, j * step, step, z, (nw[j, i], ne[j, i], se[j, i], sw[j, i])
        for start, end in CROSSINGS[case[j, i]]:
            path.append("M%.0f %.0fL%.0f %.0f" % (*crossing(start, *cell), *crossing(end, *cell)))
    return "".join(path)


def isolines(field, levels, step):
    """Contours split into thin lines and thicker ones (every fifth). levels: (height, number)."""
    thin, thick = [], []
    for z, number in levels:
        (thin if number % 5 else thick).append(isoline(field, z, step))
    return "".join(thin), "".join(thick)


def write_svg(name, width, height, align, parts, separator=""):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" preserveAspectRatio="xMid{align} slice">'
    (OUT / name).write_text(separator.join([head, *parts, "</svg>"]))
    print(OUT / name)


# --- contour lines on land ---

def hills(seed):
    return lambda x, y: (70 * value_noise(x / 280, y / 280, seed) + 30 * value_noise(x / 120, y / 120, seed + 3)
                         + 10 * value_noise(x / 50, y / 50, seed + 7) + y * 0.02)


def beach(seed):
    def height(x, y):
        w = np.clip((y - 140) / 320, 0, 1)
        return y * 0.11 + w * (13 * value_noise(x / 170, y / 55, seed) + 5 * value_noise(x / 70, y / 28, seed + 2))
    return height


def draw_contours(name, height_at, width, interval, colour):
    height, step = 2400, 10
    field = height_at(*grid(width, height, step))
    first, last = math.ceil(field.min() / interval), int(field.max() // interval)
    thin, thick = isolines(field, [(k * interval, k) for k in range(first, last + 1)], step)
    write_svg(name, width, height, "YMin", [
        f'<path fill="none" stroke="{colour}" stroke-opacity="0.15" stroke-width="0.7" d="{thin}"/>',
        f'<path fill="none" stroke="{colour}" stroke-opacity="0.26" stroke-width="1.1" d="{thick}"/>',
    ])


# --- sea: darker with every isobath, cut by a submarine canyon ---

def seabed(x, y, width, height):
    seed = 4.7
    w = np.clip((height - y) / 260.0, 0, 1)
    axis = width * 0.42 + 70 * np.sin(y / 110 + seed) + 30 * np.sin(y / 47)
    canyon = 45 * np.exp(-(x - axis) ** 2 / 2400) * np.clip((height - y - 60) / 300.0, 0, 1)
    relief = 28 * (value_noise(x / 300, y / 300, seed) - 0.5) + 10 * (value_noise(x / 110, y / 110, seed + 5) - 0.5)
    return (y - height) * 0.3 + w * relief - canyon


def draw_sea(name, width, height):
    step, interval = 8, 10
    shallow, deep = (0xE6, 0xF0, 0xF2), (0x8C, 0xB7, 0xC2)
    xs, ys = np.arange(0, width + step, step), np.arange(0, height + step, step)
    field = seabed(*grid(width, height, step), width, height)
    depths = [k * interval for k in range(-1, int(np.floor(field.min() / interval)) - 1, -1)]

    parts = [f'<rect width="{width}" height="{height}" fill="#EAF2F3"/>']
    for n, z in enumerate(depths, 1):
        t = min(1, n / max(1, len(depths) - 1)) ** 0.8
        colour = "#%02X%02X%02X" % tuple(round(s + (d - s) * t) for s, d in zip(shallow, deep))
        edge = []
        for x, column in zip(xs, field.T):
            row = np.argmax(column >= z)
            if column[row] < z:
                y = height
            elif row == 0:
                y = 0
            else:
                above, below = column[row - 1], column[row]
                y = ys[row - 1] + step * (z - above) / (below - above)
            edge.append("%d %d" % (x, round(y)))
        parts.append(f'<path fill="{colour}" d="M0 0L{"L".join(edge)}L{xs[-1]} 0Z"/>')

    thin, thick = isolines(field, [(z, n) for n, z in enumerate(depths, 1)], step)
    line = '<path fill="none" stroke="#1F5558" stroke-opacity="%s" stroke-width="%s" stroke-linecap="round" d="%s"/>'
    parts += [line % ("0.16", "0.8", thin), line % ("0.3", "1.2", thick)]
    write_svg(name, width, height, "YMax", parts, "\n")


# --- woods: grass on the dunes, then umbrella pines, palms and mangroves ---

def ellipse(x, y, rx, ry):
    return "M%.1f %.1fa%.1f %.1f 0 1 0 %.1f 0a%.1f %.1f 0 1 0 %.1f 0" % (x - rx, y, rx, ry, 2 * rx, rx, ry, -2 * rx)


def draw_woods(name, width, height):
    draws = 0

    def rnd():
        nonlocal draws
        draws += 1
        t = math.sin(draws * 91.7 + 3.1) * 43758.5453
        return t - math.floor(t)

    grass, trunks, roots, mangroves, pines, highlights, palms = ([] for _ in range(7))

    def pine(x, y, scale):
        w = (16 + rnd() * 14) * scale
        h = w * 0.32
        top = y - h * 0.4
        trunks.append("M%.1f %.1fL%.1f %.1f" % (x, y + w * 0.55, x + (rnd() - 0.5) * 6, top))
        for _ in range(4):
            pines.append(ellipse(x + (rnd() - 0.5) * w * 1.1, top - h * 0.3 + (rnd() - 0.5) * h * 0.8,
                                 w * (0.35 + rnd() * 0.25), h * (0.55 + rnd() * 0.3)))
        highlights.append(ellipse(x - w * 0.15, top - h * 0.55, w * 0.35, h * 0.3))

    def palm(x, y, scale):
        h = (26 + rnd() * 12) * scale
        r = h * 0.42
        base = y + h * 0.4
        cx, cy = x + (rnd() - 0.5) * h * 0.4, base - h
        trunks.append("M%.1f %.1fQ%.1f %.1f %.1f %.1f" % (x, base, x, base - h * 0.6, cx, cy))
        for a in (-1, -0.8, -0.45, 0.1, 0.5, 0.85, 1):
            tx, ty = cx + a * r, cy + r * (1.5 * abs(a) ** 3 - 0.75) * (0.85 + rnd() * 0.3)
            mx, my = cx + a * r * 0.6, min(cy, ty) - r * 0.3
            palms.append("M%.1f %.1fQ%.1f %.1f %.1f %.1fQ%.1f %.1f %.1f %.1fZ"
                         % (cx, cy, mx, my, tx, ty, mx, my + r * 0.36, cx, cy))

    def mangrove(x, y, scale):
        w = (18 + rnd() * 10) * scale
        h = w * 0.42
        for a in (-0.5, -0.3, -0.12, 0.12, 0.3, 0.5):
            roots.append("M%.1f %.1fQ%.1f %.1f %.1f %.1f"
                         % (x + a * w * 0.2, y, x + a * w * 0.95, y + w * 0.08, x + a * w, y + w * 0.5))
        for k in range(5):
            mangroves.append(ellipse(x + (k - 2) * w * 0.2,
                                     y - h * (0.55 - 0.09 * abs(k - 2)) + (rnd() - 0.5) * h * 0.2,
                                     w * 0.24, h * (0.42 + rnd() * 0.16)))

    trees = []
    for _ in range(round(width * height / 700)):
        x, y = rnd() * width, rnd() * height
        p = y / height
        if p < 0.5:
            if rnd() < 0.08 + p * 0.6:
                h = 4 + rnd() * 4
                grass.append("M%d %dL%d %dL%d %d" % (x - 3, y, x, y - h, x + 3, y))
        elif rnd() < (p - 0.45) * 1.3:
            trees.append((x, y, 0.7 + p * 0.6))
    for x, y, scale in sorted(trees, key=lambda tree: tree[1]):
        kind = rnd()
        (pine if kind < 0.5 else palm if kind < 0.75 else mangrove)(x, y, scale)

    grass, trunks, roots, mangroves, pines, highlights, palms = map(
        "".join, (grass, trunks, roots, mangroves, pines, highlights, palms))
    write_svg(name, width, height, "YMax", [
        f'<path fill="none" stroke="#6F8A55" stroke-opacity="0.28" stroke-linecap="round" d="{grass}"/>',
        f'<path fill="none" stroke="#6B5A45" stroke-opacity="0.35" stroke-width="1.2" stroke-linecap="round" d="{trunks}"/>',
        f'<path fill="none" stroke="#6B5A45" stroke-opacity="0.45" stroke-width="0.9" stroke-linecap="round" d="{roots}"/>',
        f'<path fill="#6F9A85" fill-opacity="0.5" d="{mangroves}"/>',
        f'<path fill="#5E7F4C" fill-opacity="0.38" d="{pines}"/>',
        f'<path fill="#A9C08A" fill-opacity="0.35" d="{highlights}"/>',
        f'<path fill="#6C8B45" fill-opacity="0.6" d="{palms}"/>',
    ])


if __name__ == "__main__":
    for suffix, width in (("", 1440), ("-phone", 390)):
        draw_contours(f"contours-coast{suffix}.svg", beach(1.3), width, 6, "#8C7450")
        draw_contours(f"contours-125{suffix}.svg", hills(3.4), width, 7, "#8C7450")
        draw_contours(f"contours-230{suffix}.svg", hills(5.5), width, 7, "#8C7450")
        draw_contours(f"contours-woods{suffix}.svg", hills(9.2), width, 7, "#7D8559")
    draw_sea("sea.svg", 1440, 640)
    draw_sea("sea-phone.svg", 390, 920)
    draw_woods("woods.svg", 1440, 460)
    draw_woods("woods-phone.svg", 390, 380)
