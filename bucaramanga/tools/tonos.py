"""Tone of the asphalt of SKBG:  <python with numpy> bucaramanga/tools/tonos.py airport-scenery/scripts
Reads research/trace/tones.npz (luminance of every cell of the captures without its paint, never the pixels) and writes research/tonos.json, which ground.tones_map lays over the
asphalt. Head 35 as the video of 24 December 2026 shows it: fresh black asphalt from s = 1031; the closed corner beside A1 is still old and pale."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, sys.argv[1])
from aptkit import config, geom  # noqa: E402

ap = config.load(os.path.join(HERE, "airport.json"))
raw = np.load(os.path.join(HERE, "research", "trace", "tones.npz"))
AREAS = {"runway": (-30, -1206, 1.0, 3.0), "A": (-127, -740, 1.0, 1.0), "golf": (-560, -335, 1.5, 1.5)}
PLAIN = .365                                                                    # luminance on the captures of ordinary asphalt, what the base texture stands for
rng = np.random.default_rng(17)


def mask(outlines, t, s):
    """True where the point (t, s) lies inside one of the outlines. t and s: two arrays of the same shape."""
    out = np.zeros(t.shape, bool)
    for o in outlines:
        p, hit = np.asarray(o, float), np.zeros(t.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            if a[1] != b[1]:
                hit ^= ((a[1] > s) != (b[1] > s)) & (t < (b[0] - a[0]) * (s - a[1]) / (b[1] - a[1]) + a[0])
        out |= hit
    return out


def blur(v, n):
    k = np.exp(-np.arange(-2 * n, 2 * n + 1) ** 2 / (2 * n * n))
    for ax in (0, 1):
        v = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 2 * n, "edge"), k / k.sum(), "valid"), ax, v)
    return v


r = ap.runways[0]
a, b = r["ends_ts"]
half = r["width"] / 2
of = lambda *use: [p["outline"] for p in ap.pavements if p["surface"] == "asphalt" and p["use"] in use]
hard, side, road = of("apron", "taxiway"), of("shoulder"), of("road", "parking")
rwy = [(a[0] - half, a[1]), (a[0] + half, a[1]), (b[0] + half, b[1]), (b[0] - half, b[1])]
new35 = json.load(open(os.path.join(HERE, "research", "asfalto35.json")))
fresh, stays = new35["fresh"], new35["old"]


def tone(name, T, S, L):
    """Tone of every cell from its luminance: runway, taxiways and aprons first, then shoulders and roads, each filled only from its own kind."""
    out, done = np.zeros(L.shape), np.zeros(L.shape, bool)
    kinds = [mask([rwy] if name == "runway" else hard, T, S), mask(side, T, S), mask(road, T, S)]
    if name == "runway":
        kinds[0] |= mask(hard, T, S)
    for i, zone in enumerate(kinds):
        zone = zone & ~done
        ok = zone & np.isfinite(L)
        if name == "runway" and i == 0:                                          # a sliver of side line or shoulder must not count
            ok &= (abs(T - a[0]) < half - 1.4) | ~mask([rwy], T, S)
        v, known, k = np.where(ok, L, PLAIN), ok.copy(), 1
        V, W = np.where(ok, L, 0), ok.astype(float)
        while not known.all() and k < 40:                                         # cells under paint or without capture: from their neighbours
            x, w = blur(V, k), blur(W, k)
            new = ~known & (w > .02)
            v[new] = x[new] / w[new]
            known |= new
            k = k + 1 if k < 4 else k * 2
        v = np.clip((v / PLAIN) ** .85 - 1, *((-.42, .42), (-.55, .15), (-.25, .25))[i])
        if i == 2:                                                               # on roads and yards the dark cells are shadows of trees and parked cars, not asphalt
            v = np.clip(blur(np.clip(v, -.05, .12), 5), -.05, .10)
        out = np.where(done, out, v) if i else v
        done |= zone
    return out, done


def rows(v):
    return np.round(v * 100).astype(int).tolist()


maps, kept = [], {}
for name, (t0, s0, ct, cs) in AREAS.items():
    L = raw[name]
    T, S = np.meshgrid(t0 + ct * (np.arange(L.shape[0]) + .5), s0 + cs * (np.arange(L.shape[1]) + .5), indexing="ij")
    v, done = tone(name, T, S, L)
    v = .75 * v + .25 * blur(v, 1)
    kept[name] = v
    maps.append(dict(t0=t0, s0=s0, ct=ct, cs=cs, rows=rows(v), **({"soft": 26} if name == "golf" else {})))                    # roads and yards go on beyond that map
    print(f"{name:7} {L.shape}  covered {done.mean():.2f}  tone {np.percentile(v[done], 5):+.2f} {np.median(v[done]):+.2f} {np.percentile(v[done], 95):+.2f}")
# head 35 again in cells of 30 cm that hold the share of fresh asphalt: the cut is a straight joint, not a staircase (yes or no per cell of 50 cm showed steps on the slanted joint in A1)
t0, s0, c, SUB = -112.0, 1020.0, .3, 4
T, S = np.meshgrid(t0 + c * (np.arange(460) + .5), s0 + c * (np.arange(540) + .5), indexing="ij")
fine = [o + c / SUB * (np.arange(n * SUB) + .5) for o, n in ((t0, 460), (s0, 540))]
share = lambda outlines: mask(outlines, *np.meshgrid(*fine, indexing="ij")).reshape(460, SUB, 540, SUB).mean((1, 3))
v = np.zeros(T.shape)
for name in ("runway", "A"):
    q = AREAS[name]
    i, j = ((T - q[0]) / q[2]).astype(int), ((S - q[1]) / q[3]).astype(int)
    use = (abs(T - a[0]) < half + 6) if name == "runway" else (abs(T - a[0]) >= half + 6)
    h, w = kept[name].shape
    v = np.where(use, kept[name][np.clip(i, 0, h - 1), np.clip(j, 0, w - 1)], v)
g = share(stays)
f = share(fresh) * (1 - g)
v = v * (1 - g) + g * np.clip(.24 + .45 * (v - np.median(v[g > .5])), .05, .42)                      # dry and dusty in December 2026: paler than on the capture
v = v * (1 - f) + f * np.clip(-.54 + .03 * rng.standard_normal(v.shape) + .12 * np.minimum(v, 0), -.62, -.44)
maps.insert(0, dict(t0=t0, s0=s0, ct=c, cs=c, rows=rows(v)))
with open(os.path.join(HERE, "research", "tonos.json"), "w") as out:
    json.dump({"maps": maps}, out, separators=(",", ":"))
print("OK    research/tonos.json", os.path.getsize(os.path.join(HERE, "research", "tonos.json")) // 1024, "KB")
