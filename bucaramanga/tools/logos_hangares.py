"""Marks of the hangars -> buildings/logos.json. Run once: python3 bucaramanga/tools/logos_hangares.py [PREVIEW.svg]

piper, cessna   official vectors of Wikimedia Commons (File:Piper_Aircraft_logo.svg, File:Cessna_Logo.svg, both marked public domain; they stay trademarks of their owners)
aviacol_*, seal, lans, aca   no vector was found: drawn here by hand, as outlines, after the videos listed in research/notes_hangares.md. No pixel of a video is used."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(HERE, "buildings", "logos.json")


# ---------------------------------------------------------------------------------------------------------------- outlines of an SVG path
def flatten(d, n=7):
    """[[(x, y), ...], ...] of the path data `d`; y still grows downwards."""
    tok = re.findall(r"[MmLlHhVvCcSsAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", d)
    out, cur, x, y, i, cmd, last = [], [], 0.0, 0.0, 0, None, None
    num = lambda k: [float(q) for q in tok[i:i + k]]
    while i < len(tok):
        if re.match(r"[A-Za-z]$", tok[i]):
            cmd = tok[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    out.append(cur)
                    x, y = cur[0]
                cur = []
                continue
        rel, k = cmd.islower(), cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if k in "ML":
            a, b = num(2)
            i += 2
            x, y = ox + a, oy + b
            if k == "M":
                if cur:
                    out.append(cur)
                cur, cmd = [(x, y)], "l" if rel else "L"
            else:
                cur = cur or [(x, y)]
                cur.append((x, y))
        elif k == "H":
            x = ox + num(1)[0]
            i += 1
            cur.append((x, y))
        elif k == "V":
            y = oy + num(1)[0]
            i += 1
            cur.append((x, y))
        elif k == "A":                                                             # circle arcs only: rx = ry, no tilt
            r, ry, _, large, sweep, ex, ey = num(7)
            assert abs(r - ry) < 1e-6, "only circular arcs"
            i += 7
            ex, ey = ox + ex, oy + ey
            h = math.dist((x, y), (ex, ey)) / 2
            r = max(r, h)
            side = (1 if large != sweep else -1) * math.sqrt(max(0.0, r * r - h * h)) / h
            cx, cy = (x + ex) / 2 - (ey - y) / 2 * side, (y + ey) / 2 + (ex - x) / 2 * side
            a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ey - cy, ex - cx)
            a1 += math.tau if sweep and a1 < a0 else -math.tau if not sweep and a1 > a0 else 0
            m = max(2, round(abs(a1 - a0) / math.radians(18)))
            cur += [(cx + r * math.cos(a0 + (a1 - a0) * j / m), cy + r * math.sin(a0 + (a1 - a0) * j / m)) for j in range(1, m + 1)]
            x, y = ex, ey
        elif k in "CS":
            q = num(6 if k == "C" else 4)
            i += len(q)
            p = [(ox + q[j], oy + q[j + 1]) for j in range(0, len(q), 2)]
            if k == "S":
                p.insert(0, (2 * x - last[0], 2 * y - last[1]) if last else (x, y))
            a = (x, y)
            for j in range(1, n + 1):
                t = j / n
                cur.append(tuple((1 - t) ** 3 * a[c] + 3 * (1 - t) ** 2 * t * p[0][c] + 3 * (1 - t) * t * t * p[1][c] + t ** 3 * p[2][c] for c in (0, 1)))
            last, (x, y) = p[1], p[2]
            continue
        last = None
    if cur:
        out.append(cur)
    return [[q for j, q in enumerate(o) if math.dist(q, o[j - 1]) > 1e-6] for o in out]


def svg(name, inks, skip=()):
    """Layers of a file of research/logos: paths of the same fill become one layer."""
    with open(os.path.join(HERE, "research", "logos", name), encoding="utf-8") as f:
        paths = re.findall(r"<path[^>]*>", f.read(), re.S)
    layers = []
    for i, p in enumerate(paths):
        if i in skip:
            continue
        ink, o = inks[re.search(r"fill[:=]\"?(#[0-9a-fA-F]{6})", p).group(1).lower()], flatten(re.search(r'\bd="([^"]*)"', p).group(1))
        o = [[(x, -y) for x, y in q] for q in o]
        if layers and layers[-1][0] == ink:
            layers[-1][1].extend(o)
        else:
            layers.append([ink, o])
    return layers


def unit(layers):
    """Width 1, centred on (0, 0)."""
    p = [q for _, o in layers for r in o for q in r]
    x0, x1, y0, y1 = min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
    w = x1 - x0
    return [[m, [[[round((x - (x0 + x1) / 2) / w, 5), round((y - (y0 + y1) / 2) / w, 5)] for x, y in r] for r in o]] for m, o in layers]


# ---------------------------------------------------------------------------------------------------------------- drawn by hand
arc = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
disc = lambda r, cx=0.0, cy=0.0, n=28: arc(cx, cy, r, r, 0, 360, n)[:-1]
move = lambda o, dx=0.0, dy=0.0, k=1.0, slant=0.0: [[((x + slant * y) * k + dx, y * k + dy) for x, y in q] for q in o]


def stroke(line, widths):
    """Outline of a line drawn with a pen of changing width."""
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        k = math.dist(a, b)
        nx, ny, w = -(b[1] - a[1]) / k, (b[0] - a[0]) / k, widths[i] / 2 if isinstance(widths, (list, tuple)) else widths / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def bold(letter, w=.21):
    """Capitals of a bold sans serif, height 1: (outlines, width)."""
    if letter == "A":
        return [[(0, 0), (.355, 1), (.605, 1), (.96, 0), (.96 - w * 1.12, 0), (.655, .21), (.305, .21), (w * 1.12, 0)], [(.365, .385), (.48, .735), (.595, .385)]], .96
    if letter == "V":
        return [[(0, 1), (w * 1.1, 1), (.46, .27), (.92 - w * 1.1, 1), (.92, 1), (.58, 0), (.34, 0)]], .92
    if letter == "I":
        return [[(0, 0), (w, 0), (w, 1), (0, 1)]], w
    if letter == "L":
        return [[(0, 0), (.64, 0), (.64, .18), (w, .18), (w, 1), (0, 1)]], .64
    if letter == "C":
        return [arc(.48, .5, .48, .52, 42, 318, 18) + arc(.48, .5, .48 - w, .52 - .185, 318, 42, 14)], .87
    if letter == "O":
        return [arc(.52, .5, .52, .52, 0, 360, 24)[:-1], arc(.52, .5, .52 - w, .52 - .185, 0, 360, 20)[:-1]], 1.04
    raise KeyError(letter)


def word(text, gap=.075, w=.21, slant=0.0):
    out, x = [], 0.0
    for i, k in enumerate(text):
        o, width = bold(k, w)
        close = .10 if text[max(i - 1, 0):i + 1] in ("AV", "VA") else 0.0
        out += move(o, x - close, slant=slant) if not slant else [[(px + x - close + slant * py, py) for px, py in q] for q in o]
        x += width + gap - close
    return out


def wings():
    """Golden wings of Aviacol with the round emblem: gold ring, globe, white brush letters AV. Width 1, from tip to tip."""
    feathers = [[(.118, .083), (.30, .078), (.505, .104), (.492, .068), (.30, .040), (.122, .040)],
                [(.128, .030), (.30, .030), (.480, .058), (.464, .024), (.30, -.004), (.128, -.010)],
                [(.128, -.020), (.29, -.014), (.446, .012), (.424, -.020), (.27, -.044), (.112, -.062)]]
    pale = [[(.14, .066), (.30, .064), (.47, .085), (.30, .052), (.14, .052)], [(.15, .016), (.30, .018), (.45, .040), (.30, .006), (.15, .004)], [(.145, -.034), (.28, -.026), (.415, -.004), (.27, -.036), (.14, -.047)]]
    both = lambda o: o + [[(-x, y) for x, y in q][::-1] for q in o]
    diamond = both([[(.147, .075), (.164, .047), (.150, .012), (.132, .042)]])
    land = [[(-.075, .045), (-.045, .070), (-.015, .055), (-.030, .025), (-.060, .010)], [(-.020, -.015), (.005, -.022), (.015, -.055), (-.004, -.085), (-.022, -.060)],
            [(.045, .060), (.078, .050), (.092, .010), (.060, .000), (.040, .028)]]
    A = [stroke([(-.078, -.052), (-.036, .018), (-.004, .092)], [.007, .013, .017]), stroke([(-.004, .092), (.006, .030), (.012, -.030)], [.015, .014, .010]), stroke([(-.066, -.002), (-.02, .004), (.036, .018)], [.006, .011, .006])]
    V = [stroke([(.018, .034), (.034, -.022), (.046, -.078)], [.012, .015, .014]), stroke([(.046, -.078), (.068, -.012), (.096, .046)], [.013, .013, .006])]
    return [["ink_gold", both(feathers)], ["ink_gold_pale", both(pale)], ["ink_plum", diamond], ["ink_gold", [disc(.146)]], ["ink_globe", [disc(.108)]], ["ink_globe_dark", land], ["ink_white", A[:1]], ["ink_white", A[1:2]],
            ["ink_white", A[2:]], ["ink_white", V[:1]], ["ink_white", V[1:]]]


def seal():
    """Round blue seal over the door of the south wall: toothed disc, two rings, head of an animal over a spinner with one blade. Its letters cannot be read: short dashes."""
    n, teeth = 30, []
    for i in range(n):
        teeth += [(.5 * math.cos(2 * math.pi * (i + k) / n), .5 * math.sin(2 * math.pi * (i + k) / n)) if k in (.15, .55) else (.462 * math.cos(2 * math.pi * (i + k) / n), .462 * math.sin(2 * math.pi * (i + k) / n)) for k in (.0, .15, .55, .72)]
    dash = []
    for lo, hi, m in ((40, 140, 15), (222, 318, 13)):
        for i in range(m):
            g = math.radians(lo + (hi - lo) * (i + .5) / m)
            d = (math.cos(g), math.sin(g))
            dash.append(stroke([(d[0] * .335, d[1] * .335), (d[0] * .392, d[1] * .392)], .018))
    head = [(-.085, .235), (-.055, .160), (.010, .175), (.050, .165), (.075, .110), (.120, .080), (.110, .015), (.070, -.020), (.030, .010), (-.010, -.030), (-.060, -.050), (-.115, -.090), (-.150, -.070), (-.135, -.010), (-.090, .040), (-.075, .110)]
    blade = [(.060, -.125), (.150, -.105), (.265, -.150), (.285, -.185), (.190, -.180), (.075, -.165)]
    return [["ink_seal", [teeth]], ["ink_seal_pale", [disc(.435)]], ["ink_seal", [disc(.412)]], ["ink_seal_pale", dash], ["ink_seal_pale", [disc(.315)]], ["ink_seal_white", [disc(.295)]],
            ["ink_seal_white", [[(x - .062, -.052), (x + .062, -.052), (x + .062, .052), (x - .062, .052)] for x in (-.365, .365)]], ["ink_seal", [[(x + dx - .014, -.032), (x + dx + .014, -.032), (x + dx + .014, .032), (x + dx - .014, .032)] for x in (-.365, .365) for dx in (-.026, .026)]],
            ["ink_seal_head", [head]], ["ink_seal", [blade]], ["ink_seal", [disc(.078, .0, -.155, 18)]], ["ink_seal_white", [arc(-.0, -.155, .055, .055, 100, 200, 8) + arc(.0, -.155, .040, .040, 200, 100, 8)]]]


def lans(ink):
    """LANS: high contrast slab letters in italics with a thin swash."""
    L = [[(0, 0), (.64, 0), (.74, .30), (.68, .30), (.56, .07), (.37, .07), (.37, .93), (.47, .93), (.47, 1), (0, 1), (0, .93), (.10, .93), (.10, .07), (0, .07)]]
    A = [[(0, 0), (.27, 0), (.27, .07), (.18, .07), (.25, .28), (.52, .28), (.58, .07), (.48, .07), (.48, 0), (1.0, 0), (1.0, .07), (.89, .07), (.62, 1), (.46, 1), (.11, .07), (0, .07)], [(.275, .35), (.50, .35), (.41, .70)]]
    N = [[(0, 0), (.27, 0), (.27, .07), (.17, .07), (.17, .78), (.64, 0), (.80, 0), (.80, .93), (.90, .93), (.90, 1), (.62, 1), (.62, .93), (.73, .93), (.73, .33), (.33, 1), (.0, 1), (.0, .93), (.10, .93), (.10, .07), (0, .07)]]
    c = arc(.36, .745, .235, .215, 28, 232, 9) + arc(.35, .265, .265, .235, 48, -150, 10)
    w = [.06, .06, .07, .08, .10, .13, .17, .20, .22, .23, .23, .22, .20, .17, .13, .10, .08, .07, .06, .06, .06]
    s = [stroke(c, w[:len(c)]), [(.56, .72), (.62, .72), (.64, 1.0), (.60, 1.0)], [(.04, .0), (.08, .0), (.12, .30), (.06, .30)]]
    out, x = [], 0.0
    for o, width in ((L, .74), (A, 1.0), (N, .90), (s[:1], .66)):
        out.append([ink, [[(px + x + .24 * py, py) for px, py in q] for q in o]])
        x += width + .02
    for q in s[1:]:
        out.append([ink, [[(px + x - .68 + .24 * py, py) for px, py in q]]])
    out.append([ink, [stroke([(.95, .16), (1.5, .17), (2.2, .10), (2.9, .02), (3.6, .06)], [.015, .035, .045, .035, .010])]])
    return out


def aca():
    """ACA: heavy black italics beside three thin strokes that rise like a wing."""
    L = [["ink_black", [[(px + .40 * 0 + .30 * py, py) for px, py in q] for q in word("ACA", .05, .25)]]]
    for k, (x, y, u, v) in enumerate(((-1.35, -.12, -.10, .58), (-1.10, -.12, .00, .36), (-.86, -.12, .02, .14))):
        L.append(["ink_black", [stroke([(x, y), (x + (u - x) * .55, y + (v - y) * .38), (u, v)], [.02, .085, .02])]])
    return L


if __name__ == "__main__":
    with open(FILE, encoding="utf-8") as f:
        data = json.load(f)
    data["piper"] = unit(svg("Piper_Aircraft_logo.svg", {"#e23942": "ink_piper_red", "#095aa7": "ink_piper_blue", "#231f20": "ink_piper"}))
    data["cessna"] = unit(svg("Cessna_Logo.svg", {"#d7083c": "ink_cessna_red", "#0063be": "ink_cessna_blue", "#000000": "ink_piper"}, skip=(3,)))
    data["aviacol_wings"] = [[m, [[[round(x, 5), round(y, 5)] for x, y in q] for q in o]] for m, o in wings()]
    data["aviacol_name"] = unit([["ink_slate", word("AVIACOL")]])
    data["seal"] = [[m, [[[round(x, 5), round(y, 5)] for x, y in q] for q in o]] for m, o in seal()]
    data["lans"] = unit(lans("ink_navy"))
    data["aca"] = unit(aca())
    with open(FILE + ".new", "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    os.replace(FILE + ".new", FILE)
    if len(sys.argv) > 1:                                                          # sheet to look at
        ink = {"ink_piper_red": "#e23942", "ink_piper_blue": "#095aa7", "ink_piper": "#3a3334", "ink_cessna_red": "#d7083c", "ink_cessna_blue": "#0063be", "ink_gold": "#e9a22c", "ink_gold_pale": "#f7d489", "ink_plum": "#4c3a50",
               "ink_globe": "#4a93b4", "ink_globe_dark": "#2c6480", "ink_white": "#fff", "ink_slate": "#53555c", "ink_seal": "#37588e", "ink_seal_pale": "#93abd0", "ink_seal_white": "#dfe3e8", "ink_seal_head": "#3f74b4", "ink_navy": "#23265e", "ink_black": "#111"}
        body = []
        for i, k in enumerate(("piper", "cessna", "aviacol_wings", "aviacol_name", "seal", "lans", "aca")):
            x, y = 220 + 420 * (i % 3), 210 + 400 * (i // 3)
            for m, o in data[k]:
                body.append(f'<path fill="{ink[m]}" fill-rule="evenodd" d="' + " ".join("M" + " L".join(f"{x + 380 * a:.2f},{y - 380 * b:.2f}" for a, b in q) + "Z" for q in o) + '"/>')
        with open(sys.argv[1], "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1200"><rect width="1280" height="1200" fill="#c9cdd2"/>{"".join(body)}</svg>')
    print({k: [len(v), sum(len(q) for _, o in v for q in o)] for k, v in data.items()})
