"""Our floor beside the satellite image, the whole airfield at once. Three answers to "is there lawn where there is asphalt?".

  S=<folder with bga/> python asfalto_olvidado.py <airport-scenery/scripts> airport.json list                                     places where our floor is lawn and the image is grey (60 s)
  S=<folder with bga/> python asfalto_olvidado.py <airport-scenery/scripts> airport.json sheet OUT.jpg FROM TO                    one small crop for each place of the last list
  S=<folder with bga/> python asfalto_olvidado.py <airport-scenery/scripts> airport.json rows OUT.jpg T0 T1 S0 S1 LENGTH PPM     a strip along the runway in rows, our border in cyan

`list` looks up to 6 m from our pavements. Grey = as much green as red and blue, neither dark nor coloured; what is left after one round of shrinking and growing, 2.5 m2 or more. Most of it is
bare earth, the shadow of a building or a roof that leans: look at each, the largest first: `sheet` puts 48 on one picture, our pavements in cyan, everything else of ours
in yellow. In December 2026 it listed 260 places on SKBG, a dozen of them real, although every other check was clean: the old asphalt round the tip of an island (132 m2), the outer half of the margin of
three exits, the end behind the 35, a track behind the 17, a way from the fire station to the taxiway, and the exit of a yard that ended 3 m before its avenue.
`rows` shows both edges of a runway of 2.4 km in four pictures: -37 -20 and 18 34, 120 m a row, 11 pixels a metre."""
import json
import math
import os
import subprocess
import sys

sys.path[:0] = [os.environ["S"] + "/bga", sys.argv[1]]
import numpy as np  # noqa: E402
import trace_ as tr  # noqa: E402  the captures as one picture: sample(t, s) -> red, green, blue
from aptkit import config, geom, png  # noqa: E402

AP = config.load(sys.argv[2])
SOFT = ("dirt", "gravel", "grass")


def fill(ring, t, s, mask, value=True):
    """Cells whose middle lies inside the ring. t, s: middles of the rows and columns, evenly spaced."""
    r = np.asarray([q[:2] for q in ring], float)
    lo, hi, step = r.min(0), r.max(0), t[1] - t[0]
    a, b = max(0, int((lo[0] - t[0]) / step) - 1), min(len(t), int((hi[0] - t[0]) / step) + 2)
    c, e = max(0, int((lo[1] - s[0]) / step) - 1), min(len(s), int((hi[1] - s[0]) / step) + 2)
    if a >= b or c >= e:
        return
    k = np.zeros((b - a, e - c), bool)
    for (ta, sa), (tb, sb) in zip(r, np.roll(r, -1, 0)):
        q = np.nonzero((t[a:b] >= min(ta, tb)) & (t[a:b] < max(ta, tb)))[0]
        if len(q):
            k[q] ^= s[None, c:e] > (sa + (t[a:b][q] - ta) / (tb - ta) * (sb - sa))[:, None]
    mask[a:b, c:e][k] = value


def floors(t, s):
    """(pavement, everything else that is no lawn: earth, buildings, woods)."""
    paved, other = np.zeros((len(t), len(s)), bool), np.zeros((len(t), len(s)), bool)
    for p in AP.pavements:
        to = other if p["surface"] in SOFT else paved
        if not p.get("holes"):
            fill(p["outline"], t, s, to)
            continue
        k = np.zeros_like(paved)
        fill(p["outline"], t, s, k)
        for h in p["holes"]:
            fill(h, t, s, k, False)
        to |= k
    for r in AP.runways:
        fill(geom.offset(r["ends_ts"], r["width"] / 2) + geom.offset(r["ends_ts"], -r["width"] / 2)[::-1], t, s, paved)
    for b in AP.buildings:
        fill(b["outline"], t, s, other)
    for f in AP.xplane.get("forests", []):
        for o in (f["outline"] if isinstance(f["outline"][0][0], list) else [f["outline"]]):
            fill(o, t, s, other)
    return paved, other


def grow(m, n):
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def places(ppm=4, reach=6.0, least=2.5):
    every = np.array([q[:2] for p in AP.pavements for q in p["outline"]], float)
    lo, hi = np.floor(every.min(0)) - 8, np.ceil(every.max(0)) + 8
    t, s = (lo[i] + (np.arange(int((hi[i] - lo[i]) * ppm)) + .5) / ppm for i in (0, 1))
    paved, other = floors(t, s)
    free = grow(paved, int(reach * ppm)) & ~grow(paved | other, 1)
    grey = np.zeros_like(free)
    for a in range(0, len(t), 400):
        b = slice(max(0, a - 1), a + 401)
        if not free[b].any():
            continue
        q, p = np.meshgrid(s, t[b])
        i = tr.sample(p, q)
        i = sum(np.roll(np.roll(i, y, 0), x, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9
        v = i.max(2)
        k = (i[..., 1] - (i[..., 0] + i[..., 2]) / 2 < -.008) & (v > .25) & ((v - i.min(2)) / np.maximum(v, .01) < .2)
        grey[b] |= k & free[b]
    grey &= grow(~grow(~grey, 2), 2)
    out = []
    while grey.any():
        first = np.argwhere(grey)
        for i, j in first:
            if not grey[i, j]:
                continue
            grey[i, j] = False
            todo, spot = [(i, j)], []
            while todo:
                a, b = todo.pop()
                spot.append((a, b))
                for c, e in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)):
                    if 0 <= c < len(t) and 0 <= e < len(s) and grey[c, e]:
                        grey[c, e] = False
                        todo.append((c, e))
            if len(spot) / ppm ** 2 >= least:
                q = np.array(spot)
                m = q[np.argmin(((q - q.mean(0)) ** 2).sum(1))]
                at = (t[m[0]], s[m[1]])
                beside = min(AP.pavements, key=lambda p: geom.outline_distance(at, p["outline"]) if min(math.dist(at, x[:2]) for x in p["outline"]) < 60 else 1e9)["name"]
                out.append((len(spot) / ppm ** 2, at, np.ptp(q, 0) / ppm, beside))
    return sorted(out, key=lambda o: -o[0])


def edge(m):
    e = np.zeros_like(m)
    e[:, 1:] |= m[:, 1:] != m[:, :-1]
    e[1:] |= m[1:] != m[:-1]
    return e


def finish(out, picture, text, size):
    png.write(out + ".png", (picture * 255).astype(np.uint8))
    font = "/System/Library/Fonts/Supplemental/Arial.ttf"
    subprocess.run(["magick", out + ".png", "-font", font, "-pointsize", str(size), "-fill", "yellow", "-undercolor", "#000000a0", *text, "-quality", "88", out], check=True)
    os.remove(out + ".png")
    print("OK   ", out)


def sheet(out, first, last, ppm=8, half=15, cols=8):
    with open(os.path.join(os.environ["S"], "olvidado.json")) as f:
        some = json.load(f)[first:last]
    n = 2 * half * ppm
    whole, text = np.zeros((-(-len(some) // cols) * (n + 4), cols * (n + 4), 3)), []
    for i, (size, t0, s0, name) in enumerate(some):
        t, s = (c - half + (np.arange(n) + .5) / ppm for c in (t0, s0))
        k = np.clip(tr.sample(*np.meshgrid(s, t)[::-1]) * 1.35, 0, 1)
        for m, colour in zip(floors(t, s)[::-1], ((1, .8, 0), (0, 1, 1))):
            k[edge(m)] = colour
        k[n // 2, n // 2 - 5:n // 2 + 5] = k[n // 2 - 5:n // 2 + 5, n // 2] = (1, 0, 0)
        y, x = i // cols * (n + 4), i % cols * (n + 4)
        whole[y:y + n, x:x + n] = k
        text += ["-annotate", f"+{x + 4}+{y + 15}", f"{first + i} {name[:26]}", "-annotate", f"+{x + 4}+{y + 31}", f"{t0} {s0}  {size:.0f} m2"]
    finish(out, whole, text, 13)


def rows(out, t0, t1, s0, s1, length, ppm):
    h, w, parts, text, y, s = round((t1 - t0) * ppm), round(length * ppm), [], [], 0, s0
    t = t0 + (np.arange(h) + .5) / ppm
    while s < s1 - 1:
        q = s + (np.arange(w) + .5) / ppm
        i = np.clip(tr.sample(*np.meshgrid(q, t)[::-1]) * 1.3, 0, 1)
        i[edge(floors(t, q)[0])] = (0, 1, 1)
        for v in np.arange(math.ceil(s / 10) * 10, s + length, 10):
            text += ["-annotate", f"+{int((v - s) * ppm) + 2}+{y + 14}", f"{v:g}"]
            i[:6, int((v - s) * ppm)] = (1, 1, 0)
        parts += [i, np.zeros((4, w, 3))]
        y, s = y + h + 4, s + length
    finish(out, np.concatenate(parts), text, 12)


if sys.argv[3] == "rows":
    rows(sys.argv[4], *map(float, sys.argv[5:11]))
elif sys.argv[3] == "sheet":
    sheet(sys.argv[4], int(sys.argv[5]), int(sys.argv[6]))
else:
    found = places()
    print(f"{len(found)} places, {sum(f[0] for f in found):.0f} m2: lawn of ours where the image is grey")
    for size, at, wide, beside in found:
        print(f"{size:7.1f} m2   {at[0]:8.1f} {at[1]:8.1f}   {wide[0]:5.1f} x {wide[1]:5.1f}   {beside}")
    with open(os.path.join(os.environ["S"], "olvidado.json"), "w") as f:
        json.dump([[round(float(x), 1) for x in (size, *at)] + [beside] for size, at, _, beside in found], f)
