"""What grows and what is bare round the airport, one value per square metre:  S=<folder of the samples> <python with numpy> cubierta.py airport-scenery/scripts
Reads mos1.npy (mean colour of every square metre of the satellite captures, made with trace.sample) and airport.json. Writes amounts, never pixels:
  research/cubierta.npz   soil, dry, lush, wood, bush (0 to 100 %) in cells of 1 m from T0, S0
  research/bosques.json   outlines of woods and scrub;   research/lagos.json   shores of both lakes"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = os.environ["S"]
sys.path.insert(0, sys.argv[1])
from aptkit import geom  # noqa: E402

T0, S0 = -700.0, -1500.0
a = np.load(S + "/mos1.npy").astype(np.float32) / 255
r, g, b = a[..., 0], a[..., 1], a[..., 2]
L = a.mean(-1)
void = (np.abs(a - .149).max(-1) < .004)
NT, NS = L.shape
T, Q = np.meshgrid(T0 + .5 + np.arange(NT), S0 + .5 + np.arange(NS), indexing="ij")
ap = json.load(open(os.path.join(HERE, "airport.json"), encoding="utf-8"))


def box(x, n):
    c = np.cumsum(np.cumsum(np.pad(x.astype(np.float64), ((n + 1, n), (n + 1, n)), mode="edge"), 0), 1)
    k = 2 * n + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / k ** 2


def soft(x, sig):
    """Blur close to a bell curve: three boxes."""
    n = max(1, round(sig * .95))
    return box(box(box(x, n), n), n) if sig >= 1 else box(x, 1)


def mask(outlines):
    out = np.zeros(L.shape, bool)
    for o in outlines:
        p = np.asarray(o, float)
        i0, i1 = max(0, int(p[:, 0].min() - T0) - 1), min(NT, int(p[:, 0].max() - T0) + 2)
        j0, j1 = max(0, int(p[:, 1].min() - S0) - 1), min(NS, int(p[:, 1].max() - S0) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        t, s = T[i0:i1, j0:j1], Q[i0:i1, j0:j1]
        hit = np.zeros(t.shape, bool)
        for u, v in zip(p, np.roll(p, -1, 0)):
            if u[1] != v[1]:
                hit ^= ((u[1] > s) != (v[1] > s)) & (t < (v[0] - u[0]) * (s - u[1]) / (v[1] - u[1]) + u[0])
        out[i0:i1, j0:j1] |= hit
    return out


def grow(m, n):
    return box(m, n) > 1e-6


def parts(m, least):
    """Mask without its pieces smaller than `least` cells."""
    seen, out, H, W = np.zeros(m.shape, bool), m.copy(), *m.shape
    for i, j in np.argwhere(m):
        if seen[i, j]:
            continue
        stack, piece = [(i, j)], []
        seen[i, j] = True
        while stack:
            x, y = stack.pop()
            piece.append((x, y))
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= u < H and 0 <= v < W and m[u, v] and not seen[u, v]:
                    seen[u, v] = True
                    stack.append((u, v))
        if len(piece) < least:
            z = np.array(piece)
            out[z[:, 0], z[:, 1]] = False
    return out


def pieces(m, most):
    """Joined pieces of a mask smaller than `most` cells, each an array of (i, j)."""
    seen, (H, W_) = np.zeros(m.shape, bool), m.shape
    for i, j in np.argwhere(m):
        if seen[i, j]:
            continue
        stack, piece = [(i, j)], []
        seen[i, j] = True
        while stack:
            x, y = stack.pop()
            piece.append((x, y))
            for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= u < H and 0 <= v < W_ and m[u, v] and not seen[u, v]:
                    seen[u, v] = True
                    stack.append((u, v))
        if len(piece) < most:
            yield np.array(piece)


def rings(f, lvl=.5, cell=1, tol=.25, least=30):
    """Closed outlines of the area where f >= lvl (marching squares), in metres."""
    f = np.pad(f[::cell, ::cell], 1)
    inside = f >= lvl
    c = inside[:-1, :-1] * 1 | inside[:-1, 1:] * 2 | inside[1:, 1:] * 4 | inside[1:, :-1] * 8
    pt = lambda i0, j0, i1, j1: (T0 + .5 + cell * (i0 - 1 + (i1 - i0) * (u := (lvl - f[i0, j0]) / (f[i1, j1] - f[i0, j0]))), S0 + .5 + cell * (j0 - 1 + (j1 - j0) * u))
    WAY = {1: ["da"], 2: ["ab"], 3: ["db"], 4: ["bc"], 6: ["ac"], 7: ["dc"], 8: ["cd"], 9: ["ca"], 11: ["cb"], 12: ["bd"], 13: ["ba"], 14: ["ad"]}
    nxt = {}
    for i, j in np.argwhere((c > 0) & (c < 15)):
        i, j, k = int(i), int(j), int(c[i, j])
        E = {"a": (i, j, i, j + 1), "b": (i, j + 1, i + 1, j + 1), "c": (i + 1, j, i + 1, j + 1), "d": (i, j, i + 1, j)}
        full = f[i:i + 2, j:j + 2].mean() >= lvl
        for p in WAY.get(k) or ((["dc", "ba"] if full else ["da", "bc"]) if k == 5 else (["ad", "cb"] if full else ["ab", "cd"])):
            nxt.setdefault(E[p[0]], []).append(E[p[1]])
    out = []
    while nxt:
        k = next(iter(nxt))
        ring, cur = [k], nxt[k].pop()
        if not nxt[k]:
            del nxt[k]
        while cur != k and cur in nxt:
            ring.append(cur)
            n = nxt[cur].pop()
            if not nxt[cur]:
                del nxt[cur]
            cur = n
        p = [pt(*e) for e in ring]
        if len(p) < 6:
            continue
        for eps in (tol, tol / 2, tol / 4):
            q = geom.clean(geom.simplify(p, eps, closed=True))
            if len(q) >= 4 and geom.is_simple(q):
                if abs(geom.area2(q)) / 2 >= least:
                    out.append([[round(x, 1), round(y, 1)] for x, y in q])
                break
    return out


EARTH = ("dirt", "gravel")
pav = mask([p["outline"] for p in ap["pavements"] if p.get("surface") not in EARTH])
tracks = mask([p["outline"] for p in ap["pavements"] if p.get("surface") in EARTH and p["use"] == "road"])
YARDS = ("Restaurantes_Oeste",)                                                                  # outlines round a whole yard, most of it open ground: its earth is read like any other, but nothing is planted
house = mask([q["outline"] for q in ap["buildings"] if q.get("outline") and q["name"] not in YARDS])
yard = mask([q["outline"] for q in ap["buildings"] if q["name"] in YARDS])
field = mask([ap["boundary"]])
runway = (np.abs(T) < 60) & (np.abs(Q) < 1240)
strips = ((T > -75) | (T > -128) & (Q > -590) | (T > -141) & (Q > -590) & (Q < -335)) & (T < 72) & (np.abs(Q) < 1245)                  # lawns between the drains, mown: no trees, no bare earth

# ------------------------------------------------------------------------------------------------------------------- lakes
wet = {}
smooth_ = box(L * L, 2) - box(L, 2) ** 2 < .024 ** 2


def pool(seed, top):
    """Smooth, dark and blue cells joined to the seed."""
    m = (soft(L, 1.2) < top) & smooth_ & (soft(b - r, 1.2) > .035)
    i, j = int(seed[0] - T0), int(seed[1] - S0)
    keep, stack = np.zeros(m.shape, bool), [(i, j)]
    keep[i, j] = True
    while stack:
        x, y = stack.pop()
        for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if m[u, v] and not keep[u, v]:
                keep[u, v] = True
                stack.append((u, v))
    return keep


for name, seeds, top in (("south", ((-270, 440), (-205, 230), (-190, 300)), .118), ("north", ((-150, -830),), .142)):
    keep = np.any([pool(q, top) for q in seeds], 0)
    keep = grow(box(keep, 1) > .34, 2) & (soft(L, .8) < top + .022)                             # the window of the roughness eats two metres of the shore
    if name == "south":                                                                          # a thin cloud lies across the eastern arm
        across = mask([[(-203, 262), (-181, 262), (-174, 300), (-174, 345), (-190, 372), (-214, 372), (-214, 340), (-206, 310)]])
        keep |= across & (soft(L, 2) < .235) & (soft(b - r, 2) > .02) & (soft(g - r, 2) < .055)
    keep = ~grow(~grow(keep, 3), 3)
    keep = parts(~parts(~keep, 200), 3000)
    f = soft(keep, 2.0)
    q = max(rings(f, .5, 1, .3), key=lambda q: abs(geom.area2(q)))
    wet[name] = q
    print(f"lake {name}: {len(q)} points, {abs(geom.area2(q)) / 2:.0f} m2, t {min(p[0] for p in q)} to {max(p[0] for p in q)}, s {min(p[1] for p in q)} to {max(p[1] for p in q)}")
water = mask(wet.values())

# ------------------------------------------------------------------------------------------------------- woods, scrub, soil, dry grass
blue = (r - b) / np.maximum(L, .04)
rough = np.sqrt(np.maximum(box(L * L, 5) - box(L, 5) ** 2, 0)) / np.maximum(box(L, 5), .04)
green = soft(g - r, 2) / np.maximum(soft(L, 2), .04)                                            # crowns .24 to .48, dry scrub .06 to .09, whatever the haze of the capture
dark = np.clip((.325 - soft(L, 2)) / .05, 0, 1) * np.clip((green - .13) / .07, 0, 1) * np.clip((-.02 - soft(blue, 2)) / .06, 0, 1)
no = pav | tracks | house | water | void
share = lambda v, sig: soft(v * ~no, sig) / np.maximum(soft(~no, sig), .25)                       # mean of the cells that show ground: a road or a shore must not thin out the wood beside it
W = share(dark, 3.0)
brown = share(np.clip((.335 - soft(L, 2)) / .05, 0, 1) * np.clip((green - .035) / .05, 0, 1) * np.clip((rough - .17) / .07, 0, 1), 3.0)      # crowns with little green, beside roads and shores: dark and very rough
wood = ((W > .46) & (share(rough, 3) > .135) | (brown > .5) & (share(rough, 3) > .21)) & ~strips  # meadows are as dark in some captures, but smooth
wood &= ~field | (share(rough, 3) > .28)                                                          # inside the fence a dark patch of grass (.21) is no wood; groups of crowns are .30 to .57
bush = (share(np.clip((green - .17) / .06, 0, 1) * np.clip((L - .24) / .05, 0, 1), 3.0) > .5) & ~runway & ~field & ~wood
wood = parts(wood, 120)
for piece in pieces(~wood, 2600):                                                                # gaps that are no clearing: small ones, crowns under haze, and letters of the map (white strokes on dark leaves)
    i, j = piece[:, 0], piece[:, 1]
    busy = no[i, j].mean() + bush[i, j].mean()
    light, tree = L[i, j].mean(), rough[i, j].mean()                                             # a clearing is smooth (.09 to .13); crowns under haze are dark and rough, but less green
    if len(piece) < 90 or busy < .2 and light < .30 and tree > .16:
        wood[i, j] = True
        bush[i, j] = False
    if os.environ.get("HOLES") and len(piece) >= 90:
        print(f"hole {len(piece):5} m2 at t {T[i, j].mean():.0f} s {Q[i, j].mean():.0f}  covered {busy:.2f} rough {rough[i, j].mean():.2f} green {green[i, j].mean():.2f} light {L[i, j].mean():.2f} top {L[i, j].max():.2f}", "filled" * bool(wood[i[0], j[0]]))
slope = (share(np.clip((green - .17) / .06, 0, 1) * np.clip((.33 - soft(L, 2)) / .05, 0, 1), 3.0) > .5) & ~runway & ~field & ~wood & ~bush
slope = parts(~parts(~slope, 60) & ~wood & ~bush & ~runway & ~field, 400)                         # green and even: the steep banks under bushes, half a metre to a few metres high

# ------------------------------------------------------------------------------------------------------------- what is planted, and where
# The satellite shows crowns; a forest wants the places of the trunks. Until 1.4.0 the edge of the crowns was used for the trunks, so the crowns reached up to 12 m beyond them, over the fence
# and to 13 m from the centre line of taxiway A (capture 108 of the owner). Now the trunks stand inside that edge, and beside the taxiways of the airliners the plants grow taller with the
# distance, as on the video of 24 December 2026: grass behind the fence, then bushes, then small trees, then the wood.
AIRLINERS = ("Eje A", "Eje salida", "Eje B", "Eje C", "Eje D", "Giro")
CLEAR = {"wood": 52, "slope": 42, "scrub": 32}                                                    # least metres from a trunk to the centre line


def metres_to(lines, reach=60):
    """Metres from every cell to the nearest line, never more than `reach`."""
    d = np.full(L.shape, reach, np.float32)
    for p in lines:
        for u, v in zip(p, p[1:]):
            i = slice(*(int(np.clip(k, 0, NT)) for k in (min(u[0], v[0]) - reach - T0, max(u[0], v[0]) + reach + 1 - T0)))
            j = slice(*(int(np.clip(k, 0, NS)) for k in (min(u[1], v[1]) - reach - S0, max(u[1], v[1]) + reach + 1 - S0)))
            x, y, e = T[i, j] - u[0], Q[i, j] - u[1], (v[0] - u[0], v[1] - u[1])
            k = np.clip((x * e[0] + y * e[1]) / max(1e-9, e[0] ** 2 + e[1] ** 2), 0, 1)
            d[i, j] = np.minimum(d[i, j], np.hypot(x - k * e[0], y - k * e[1]))
    return d


def trunks(m, n):
    """Cells n metres inside the edge of the crowns; rows too narrow for that keep their middle."""
    core = ~grow(~m, n)
    return core | m & ~grow(core, n + 1) & ~grow(~m, 1)


fence = np.zeros(L.shape, bool)
for line in ap["tools"]["fence"].values():
    for u, v in zip(line, line[1:]):
        n = int(np.hypot(v[0] - u[0], v[1] - u[1]) * 2) + 2
        i, j = ((np.linspace(u[k], v[k], n) - o).astype(int) for k, o in ((0, T0), (1, S0)))
        ok = (i >= 0) & (j >= 0) & (i < NT) & (j < NS)
        fence[i[ok], j[ok]] = True
# roads of X-Plane 11 that stay (terrain file of the owner, not in the repository): no trunk on them nor within 7 m of their middle (1.5.0 had trees on nine)
tile, streets = os.path.join(HERE, *ap["xplane"].get("base_tile", "-").split("/")), np.zeros(L.shape, bool)
if os.path.isfile(tile):
    from aptkit import config, dsf
    close = [q for q in dsf.roads_kept(config.load(os.path.join(HERE, "airport.json")), tile) if min(p[0] for p in q) < T0 + NT and max(p[0] for p in q) > T0 and min(p[1] for p in q) < S0 + NS and max(p[1] for p in q) > S0]
    streets = metres_to(close, 12) < 7
    print(f"{len(close)} roads of X-Plane 11 stay")
else:
    print("roads of X-Plane 11 not known: trees may stand on them")
stay = streets | grow(yard, 4) | grow(pav, 4) | grow(tracks, 3) | grow(house, 4) | grow(water, 1) | void | (np.abs(T) < 75) & (np.abs(Q) < 1250) | grow(fence, 3)
to_taxi, crowns, low = metres_to([q["points"] for q in ap["taxi_lines"] if q["name"].startswith(AIRLINERS)]), wood | bush | slope, wood | slope
sown = {"wood": wood & (to_taxi >= CLEAR["wood"]) & trunks(crowns, 4),
        "scrub": (bush & (to_taxi >= CLEAR["scrub"]) | low & (to_taxi >= CLEAR["scrub"]) & (to_taxi < CLEAR["slope"])) & trunks(crowns, 1),
        "slope": (slope & (to_taxi >= CLEAR["slope"]) | wood & (to_taxi >= CLEAR["slope"]) & (to_taxi < CLEAR["wood"])) & trunks(crowns, 2)}
sown = {k: parts((soft(m & ~stay, 2) > .5) & ~stay, {"wood": 250, "scrub": 120, "slope": 250}[k]) for k, m in sown.items()}
under_wood, under_bush = grow(sown["wood"], 4) & crowns, grow(sown["scrub"] | sown["slope"], 2) & crowns
bare = crowns & ~under_wood & ~under_bush                                                         # nothing is planted here: its ground is that of the meadow beside it
BUTTONS = [((289.7, 155.7), 15.0), ((291.0, 170.0), 5.0)]                                         # buttons of the map lie over the ground there: a round lawn in the middle of a yard
button = np.any([np.hypot(T - t, Q - s) < k for (t, s), k in BUTTONS], 0)
known = ~(grow(pav, 2) | grow(house, 3) | grow(tracks, 1) | grow(water, 1) | void | bare | button)


def filled(v, sig):
    """Amounts under pavements, roofs and water taken from their neighbours; the rest only a little softer."""
    x, w = soft(v * known, 4), soft(known, 4)
    x2, w2 = soft(v * known, 14), soft(known, 14)
    far = np.where(w2 > .02, x2 / np.maximum(w2, .02), 0)
    near = np.where(w > .15, x / np.maximum(w, .15), far)
    return np.clip(soft(np.where(known, v, near), sig), 0, 1)


bright, warm = np.clip((L - .36) / .34, 0, 1), np.clip(((r - b) / np.maximum(L, .05) - .05) / .10, 0, 1)
soil = filled(bright * warm * ~wood, .8)
dry = filled(np.clip((r - g + .012) / .045, 0, 1) * np.clip((.50 - L) / .12, 0, 1) * ~wood, 1.6)
mown = soft(strips, 3)
dry, soil = np.maximum(dry, .8 * soft(soil, 3) * mown), soil * (1 - np.clip(1.6 * mown, 0, 1))          # worn grass there, no patches of sand
# graded earth of the works of December 2026 (videos of the 22nd and the 24th, not yet on the satellite): the islands beside C and D are being drained
WORKS = [[(-36, -84), (-72, -90), (-82, -108), (-82, -180), (-64, -204), (-40, -182), (-33, -120)], [(-40, 8), (-70, 2), (-83, 12), (-84, 120), (-78, 190), (-52, 214), (-34, 150), (-34, 40)],
         [(-40, 396), (-60, 384), (-80, 372), (-82, 330), (-60, 318), (-38, 344)]]
dug = soft(mask(WORKS), 6)
soil, dry = np.maximum(soil, .38 * dug), np.maximum(dry, .75 * dug)
lush = filled(np.clip((g - r - .02) / .06, 0, 1), 2.4)
pct = lambda v: np.round(v * 100).astype(np.uint8)
np.savez_compressed(os.path.join(HERE, "research", "cubierta.npz"), t0=T0, s0=S0, cell=1.0, soil=pct(soil), dry=pct(dry), lush=pct(lush),
                    wood=pct(np.clip(soft(under_wood & ~no, 1.5), 0, 1)), bush=pct(np.clip(soft(under_bush & ~under_wood & ~no, 1.5), 0, 1)), water=water.astype(np.uint8))
json.dump({"note": "Shores of the lakes on the satellite captures: dark, blue and smooth water, outlined every metre and smoothed over 2 m", "source": "research/satellite.json", "lakes": wet},
          open(os.path.join(HERE, "research", "lagos.json"), "w"), separators=(",", ":"))

# ----------------------------------------------------------------------------------------------------------- outlines for the forests
areas = []
for kind, least in (("wood", 60), ("scrub", 40), ("slope", 60)):                                   # the outline of the trunks lies inside its floor: with the least area of the floor, five small floors stayed without any tree
    m = sown[kind]
    f = soft(m, 1.5)
    R = rings(f, .5, 2, 1.0, 60)
    A = [geom.area2(q) / 2 for q in R]
    sign = np.sign(A[int(np.argmax(np.abs(A)))])
    outer = sorted((q for q, x in zip(R, A) if x * sign > 0 and abs(x) >= least), key=lambda q: -abs(geom.area2(q)))
    done = [dict(kind=kind, outline=q, holes=[], area=round(abs(geom.area2(q)) / 2)) for q in outer]
    for q, x in zip(R, A):
        if x * sign < 0:
            home = [d for d in done if geom.inside(q[0], d["outline"])]
            if home:
                min(home, key=lambda d: d["area"])["holes"].append(q)
    areas += done
    print(f"{kind}: {len(done)} areas, {sum(len(d['holes']) for d in done)} holes, {sum(len(d['outline']) + sum(map(len, d['holes'])) for d in done)} points, {m.sum() / 1e4:.1f} ha")
json.dump({"note": "Woods and scrub round the airport: dark, bluish and rough cells of the satellite captures (woods), bright green ones (scrub) and dark green, even ones (slope: bushes), smoothed over 3 m, for the places of the trunks: 4 m inside the edge of the crowns (woods), 1 to 2 m (bushes); 4 m free beside pavements and roofs, 3 m beside the fence; from the centre lines of the taxiways of airliners 52 m (woods), 42 m (slope), 32 m (scrub)",
           "source": "research/satellite.json", "areas": areas}, open(os.path.join(HERE, "research", "bosques.json"), "w"), separators=(",", ":"))

# picture to compare with the capture
pic = np.full(L.shape + (3,), (.30, .34, .16), np.float32)
lay = lambda w, c: pic.__setitem__(slice(None), pic * (1 - w[..., None]) + np.array(c) * w[..., None])
lay(dry * .9, (.44, .37, .22)); lay(lush * .4, (.24, .36, .14)); lay(soil, (.80, .70, .54)); lay(soft(under_bush & ~no, 1), (.36, .52, .22)); lay(soft(under_wood & ~no, 1), (.12, .20, .10)); lay(water * 1.0, (.05, .10, .25)); lay(pav * 1.0, (.45, .45, .47)); lay(house * 1.0, (.9, .9, .9))
np.save(S + "/cubierta_pic.npy", (np.clip(pic, 0, 1) * 255).astype(np.uint8))
