"""Everything that stands on the ground of SKBG: fence, masts, lamps, gardens, trees, vehicles, people, signs and lights. Run after plan.py:
python3 bucaramanga/tools/place.py airport-scenery/scripts bucaramanga/airport.json
Places: (u, v) of the main apron or (t, s) of the runway. Lamps, posts, palms and trees come from Street View of August 2023 and from the satellite, vehicles and equipment from the
videos of 22 and 24 December 2026 (research/evidence.md)."""
import json
import math
import os
import random
import runpy
import sys

sys.path.insert(0, sys.argv[1])
from aptkit import config, geom  # noqa: E402

PATH = sys.argv[2]
ap = config.load(PATH)
with open(PATH, encoding="utf-8") as f:
    d = json.load(f)
rnd = random.Random(29)
H = lambda dt, ds: round(ap.frame.true_heading(dt, ds), 2)
NORTH, SOUTH, EAST, WEST = H(0, 1), H(0, -1), H(1, 0), H(-1, 0)              # directions of the plan (+s, -s, +t, -t), not of the compass
U, V = (-.85477, .51902), (.51902, .85477)
F = lambda u, v: (-245.6 + U[0] * u + V[0] * v, -8.1 + U[1] * u + V[1] * v)
UV = lambda t, s: ((t + 245.6) * U[0] + (s + 8.1) * U[1], (t + 245.6) * V[0] + (s + 8.1) * V[1])
HU = lambda a, b: H(U[0] * a + V[0] * b, U[1] * a + V[1] * b)                 # heading of the direction (a, b) given in (u, v)
PU, MU, PV, MV = HU(1, 0), HU(-1, 0), HU(0, 1), HU(0, -1)
ground = ap.ground_z() or (lambda t, s: 0.0)
paved = [(p["name"], p["use"], p["outline"], p.get("holes", [])) for p in ap.pavements]
objects, library, raw = [], [], []


def put(model, t, s, heading, **k):
    objects.append(dict(model=model, ts=[round(t, 3), round(s, 3)], heading_true=round(heading % 360, 2), **k))


def lay(model, p, u, step):
    """A length of fence, railing or kerb from p along u: `slope` makes it follow the ground (X-Plane turns objects only around their vertical)."""
    rise = (ground(p[0] + u[0] * step, p[1] + u[1] * step) - ground(*p)) / step
    put(model, *p, H(*u), **({"slope": round(max(-.6, min(.6, rise)), 3)} if abs(rise) >= .005 else {}))


def lib(path, t, s, heading, **k):
    library.append(dict(path=path, ts=[round(t, 2), round(s, 2)], heading_true=round(heading % 360, 1), **k))


def tilt(p, u, step):
    """Slope for a hedge, in steps of 4 % because each step is one more file. Where the ground falls away under a part of it, the whole piece stands that much deeper."""
    k = round((ground(p[0] + u[0] * step, p[1] + u[1] * step) - ground(*p)) / step / .04) * .04
    k = round(k, 2) if abs(k) > .01 else 0
    gap = max(ground(*p) + k * y - ground(p[0] + u[0] * y + u[1] * x, p[1] + u[1] * y - u[0] * x) for y in (0, .5, 1, 1.5, step) for x in (-.45, 0, .45))
    return {**({"slope": k} if k else {}), **({"agl": -round(gap - .02, 2)} if gap > .08 else {})}


def own(name, t, s, heading, glass=False, sims=("xp11", "xp12"), **k):
    for e in ("", "_vidrio") if glass else ("",):
        raw.append(dict(file=f"objects/xplane/SKBG_{name}{e}.obj", ts=[round(t, 2), round(s, 2)], heading_true=round(heading % 360, 2), sims=list(sims), **k))


def along(a, b, step):
    """Sections from a to b, never farther apart than step."""
    long = math.dist(a, b)
    if long < .05:
        return
    n = max(1, math.ceil(long / step - .02))
    u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    for i in range(n):
        yield (a[0] + u[0] * long * i / n, a[1] + u[1] * long * i / n), u, long / n


def fit(a, b, size, short=None):
    """Pieces of one fixed length from a to b. The last one ends at b, over a part of the one before: a piece that starts where the others would have it sticks out at the corner.
    short: length of the pieces for the rest, instead of that overlap."""
    long = math.dist(a, b)
    if long < .05:
        return
    u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = int(long / size + .02) if short else max(1, math.ceil(long / size - .02))
    for i in range(n):
        x = max(0, min(size * i, long - size))
        yield (a[0] + u[0] * x, a[1] + u[1] * x), u, size
    if short and long - size * n > .04:
        for i in range(math.ceil((long - size * n) / short - .04)):
            x = max(0, min(size * n + short * i, long - short))
            yield (a[0] + u[0] * x, a[1] + u[1] * x), u, short


def on(q, uses=("road", "parking", "taxiway", "apron", "runway"), but=()):
    """Name of the pavement under the point, or ''. `but`: beginnings of names that do not count."""
    return next((n for n, use, o, holes in paved if use in uses and not n.startswith(but) and geom.inside(q, o) and not any(geom.inside(q, h) for h in holes)), "")


# ----------------------------------------------------------------------------- fence, green mesh, sections of 2.57 m, outside on the right
SOFT = ("Hombro", "Orilla", "Tierra", "Canal", "Base bajo", "Borde", "Punta", "Huella", "Anillo")
k = fails = 0
for name, line in d["tools"]["fence"].items():
    for a, b in zip(line, line[1:]):
        for p, u, step in fit(a, b, 2.5):
            c = (p[0] + u[0] * step / 2, p[1] + u[1] * step / 2)
            hit = [n for n, use, q, _ in paved if geom.inside(c, q) and not n.startswith(SOFT)]
            if hit and fails < 6:
                print(f"FAIL  fence {name} over {hit[0]} at {c[0]:.1f}, {c[1]:.1f}")
                fails += 1
            strut = (p[0] - u[1] * 1.35, p[1] + u[0] * 1.35)                                              # foot of the brace, inside the fence
            free = all(not geom.inside(strut, o["outline"]) and geom.outline_distance(strut, o["outline"]) > .4 for o in d["buildings"])
            lay("fence_brace" if k % 10 == 5 and free else "fence_section", p, u, step)
            k += 1

# western side (video of 24 December 2026, seconds 198 to 268; satellite): white plates on the fence of the slope, railing of the edge, farm fences and the units of the hill
for q in (-52, -63, -68, -75, -87, -98, -108, -121, -136, -147, -158, -171, -187, -198, -204, -218, -236):
    put("fence_plate", 128.7, q, SOUTH)
for line in d["tools"]["railing"]:
    for a, b in zip(line, line[1:]):
        for p, u, step in fit(a, b, 2.6):
            lay("railing_west", p, u, step)
for line in ([(141.4, -34.6), (147, -32.8), (160, -32.6), (200, -31.8), (215, -31.6), (232, -32.6), (245, -33.4)], [(96, 1052.6), (106, 1042), (113, 1031), (116.8, 1018), (117.6, 1000), (117.8, 975), (117.4, 950), (112, 931)]):
    for a, b in zip(line, line[1:]):
        for p, u, step in fit(a, b, 3.0):
            lay("fence_farm", p, u, step)
for name, t, s in (("met_mast", 85.4, 1000.5), ("cabinet_grey", 86.9, 1003.5), ("solar_panel", 87.2, 1006.7), ("cabin_blue", 101.4, 1006.5), ("stairs_low", 79.9, 997.3), ("boxes_pair", 92.1, 987.5), ("box_post", 90.6, 982.3), ("pole_panel", 89.7, 969.0),
                   ("cabinet_grey", 92.6, 947.3), ("mast_banded", 89.3, 944.5), ("stairs_high", 79.9, 938.3), ("garita", 91.6, 934.4), ("stone_drop", 85.6, 1052.3), ("scatter_unit", 86.0, -13.8), ("stairs_low", 79.9, -18.6), ("hut_crest", 125.4, -54.8), ("sock_cabinet", 73.0, 769.8)):
    put(name, t, s, EAST)
put("pergola", 100.6, -416.0, SOUTH)

for a, b in d["tools"]["gates"]:
    long = math.dist(a, b)
    u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    P = lambda x: (a[0] + u[0] * x, a[1] + u[1] * x)
    if long < 6.7:                                                                                    # narrow gate: two leaves of 2.3 m
        put("gate_leaf_s", *P(long / 2 - 2.40), H(*u))
        put("gate_leaf_s", *P(long / 2 + 2.40), H(-u[0], -u[1]))
    elif long < 12:                                                                                   # gates of the tracks: two leaves of 3.3 m and the fence up to them
        put("gate_leaf", *P(long / 2 - 3.34), H(*u))
        put("gate_leaf", *P(long / 2 + 3.34), H(-u[0], -u[1]))
        for c in (P(0), P(long / 2 + 3.4)):
            for p, w, step in fit(c, (c[0] + u[0] * (long / 2 - 3.4), c[1] + u[1] * (long / 2 - 3.4)), 2.5):
                lay("fence_section", p, w, step)
    else:                                                                                             # access of the works: the fence comes up to the road, the way is closed with the red barriers of the videos
        for p, w, step in fit(a, P(long - 10.6), 2.5):
            lay("fence_section", p, w, step)
        for x in (10.0, 5.7):
            lay("barrier_red", P(long - x), u, 3.8)


def off(q, uses=("road", "parking", "taxiway"), gap=.6, most=3.2):
    """A post never stands in a lane: the point, or the nearest place `gap` metres outside the pavement."""
    q = tuple(q)
    if not on(q, uses):
        return q
    best = None
    for r in [x * .2 for x in range(1, int(most / .2) + 1)]:
        for i in range(36):
            c = (q[0] + r * math.cos(i * math.pi / 18), q[1] + r * math.sin(i * math.pi / 18))
            if not on(c, uses) and all(not on((c[0] + gap * math.cos(j * math.pi / 4), c[1] + gap * math.sin(j * math.pi / 4)), uses) for j in range(8)):
                best = c
                break
        if best:
            print(f"      post moved {r:.1f} m off {on(q, uses)}: {q[0]:.1f}, {q[1]:.1f}")
            return best
    print(f"WARN  post left in {on(q, uses)} at {q[0]:.1f}, {q[1]:.1f}")
    return q


# --------------------------------------------------------------------------------------------------------------- masts, lamps, posts
# apron masts: feet measured on the photo taken from the tower (December 2025) and on the satellite; (u, v, aim u, aim v)
MASTS = [(17.4, -64.0, 26, 0), (55.8, -62.5, 56, 0), (91.6, -63.3, 92, 0), (141.3, -62.6, 140, 0), (184.0, -62.7, 184, 0), (229.3, -66.6, 226, 0)]
MASTS_S = [(91.95, 83.0, 92, 20), (135.4, 83.0, 134, 20), (189.6, 82.9, 188, 20), (232.3, 82.7, 226, 20)]        # southern edge, lower
MASTS_H = [(-214.4, -280.4, 30, 0), (-285.7, -245.0, 30, 0), (-287.4, -213.0, 30, 0), (-289.3, -171.35, 30, 0), (-246.5, -150.6, 0, 30), (-214.4, -215, 30, 0), (-214.4, -174, 30, 0), (-214.4, -154.4, 30, 4)]       # (t, s, aim)
DOUBLE = [(83.0, -171.6), (108.2, -172.1), (133.3, -172.1), (158.1, -172.1), (183.0, -172.1), (85.6, -135.7), (109.0, -135.7), (133.5, -135.7), (158.0, -135.7), (183.0, -135.7)]                 # arms across the road
MEDIAN = [(194.6, -191.9), (166.8, -198.7), (139.6, -205.9)]
SINGLE = [(209.4, -167.6, .55, -.83), (211.6, -144.0, .6, .8), (245.0, -122.2, 0, 1), (219.9, -122.4, 0, 1), (205.8, -122.3, 0, 1), (62.6, -150.0, 1, 0)]
LAMP_ROAD = [(262.1, -109.6, .24, .97), (236.0, -166.0, .6, .8)]                                       # in the median of the access road: (u, v, way of the road)
ORANGE = [(100.3, -171.35, 1), (118.4, -171.35, 1), (136.6, -171.35, 1), (155.4, -171.35, 1), (175.2, -171.35, 1), (194.2, -171.35, 1), (94.6, -154.0, -1), (111.9, -154.0, -1), (129.6, -154.0, -1), (147.0, -154.0, -1), (164.0, -154.0, -1), (182.4, -154.0, -1),
          (81.3, -167.4, 1), (76.35, -156.4, 0), (76.35, -148.2, 0), (209.4, -161.8, -1), (211.6, -147.6, -1)]                                                      # last number: way of its arm along v (0: along +u)
GARDEN = []                                                                                           # the two lamps of 2023 beside the tower: no longer there on V2 (22 Dec 2026, 289-292 s)
POLES = [F(141.3, -198.0), F(118.0, -201.6), F(96.0, -205.4)]
POLES_G = [(-347.9, -264.0, -1.0, -.8), (-348.3, -273.5, -.6, 1.0)]                                        # beside the gate of the air traffic building: (t, s, way of the arm)
MASTS_H = [(*off(q[:2]), *q[2:]) for q in MASTS_H]
GARDEN = [off(q) for q in GARDEN]
put("pole_transformer", *F(197.2, -184.5), HU(.5, -.86))
put("pole_double", -348.4, -262.5, H(4.3, -7.3))
put("pole_transformer", -349.55, -274.8, H(-1, .6))
put("pole_transformer", -339.5, -266.2, H(1, 1))
put("obelisk", *F(152.8, -193.35), HU(0, -1))
# sidewalk beside the road of the CGAB: yellow railings at its two culverts and along its ramp, and the poles of the power line that ends at the gate (panoramas of August 2023, satellite)
for a, b in (((-354.6, -252.4), (-357.1, -248.3)), ((-364.2, -237.4), (-366.9, -233.4)), ((-381.2, -211.7), (-383.4, -207.4)), ((-383.4, -207.4), (-385.4, -203.0))):
    put("rail_yellow", *a, H(b[0] - a[0], b[1] - a[1]), slope=round((ground(*b) - ground(*a)) / math.dist(a, b), 2))
for t, s, a, b in ((-380.2, -212.85, .86, .51), (-389.9, -190.6, .97, .25), (-394.0, -171.6, .93, .37)):
    put("pole_power", t, s, H(-b, a))
put("shed_blue_a", -275.8, -372.4, H(144, 18))                                                           # two sheds on the meadow of the air traffic building
put("shed_blue_b", -261.1, -386.5, H(-18, 81))                                                           # both corrected for the lean of the satellite
for q in ((150.4, -194.7), (148.6, -194.6), (151.0, -191.9)):
    put("pole_black", *F(*q), PU)
put("billboard_steel", *F(240.4, -137.7), HU(.893, .45))
put("gas_tank", *F(235.8, -128.6), PU)
put("board_post", -283.4, -94.4, H(1, .2))
# access road: raised median, row of road blocks with their posts, signs of the verge, row of barriers before the lane of the taxis (Street View of August 2023, satellite of December 2026)
for a, b in zip(d["tools"]["median"], d["tools"]["median"][1:]):
    for p, u, step in fit(a, b, 2.0):
        lay("median", p, u, step)
line = d["tools"]["tachas"]
for i in range(int(geom.length(line) / 3.4)):
    a, b = geom.along(line, 3.4 * i)[0], geom.along(line, 3.4 * i + 3.4)[0]
    long = math.dist(a, b)
    lay("road_blocks", a, ((b[0] - a[0]) / long, (b[1] - a[1]) / long), long)
    put("delineator", *a, 0)
for u, v in ((259.6, -147.5), (252.4, -159.3), (246.6, -167.5), (241.8, -172.7)):                     # curve markers for the traffic that comes from the south
    put("sign_curve", *F(u, v), HU(.5, .866))
put("sign_resalto", *F(260.6, -145.6), HU(.4, .92))
put("sign_narrow", *F(246.9, -135.6), HU(-.45, -.89))
put("sign_back", *F(259.6, -122.2), HU(.3, .95))
put("sign_back", *F(275.4, -100.6), HU(.24, .97))
put("sign_pare", *F(239.6, -144.5), HU(-.94, .34))
put("sign_pare", *F(249.4, -122.2), HU(-1, 0))
for i in range(3):
    p, q = F(252.3 - .07 * i, -122.7 + 1.9 * i), F(252.3 - .07 * i - .04, -122.7 + 1.9 * i + 1)
    lay("barrier_unit", p, (q[0] - p[0], q[1] - p[1]), 1.88)
put("portal_electric", *F(273.5, -112.5), HU(.24, .97))
put("cabinet_grey", *F(275.2, -111.0), HU(-.97, .24))
# way into the car park (Street View of March 2023) and lawn before the terminal (August 2023)
put("roof_small", *F(44.85, -124.5), PV)
for u in (201.0, 202.7, 204.2):                                                                       # stops under the small roof beside the way out
    put("wheel_stop", *F(u, -139.0), PV)
put("ticket_island", *F(141.9, -171.2), PV)
put("sign_p", *F(144.5, -173.4), MV)
put("sign_no_parking", *F(118.4, -135.1), MU)
put("sign_resalto", *F(119.9, -135.1), MU)
# hill of the antennas: towers triangulated on three pictures, yard beside the north road
for name, u, v in (("tower_yard", 233.2, -196.75), ("tower_dish", 246.3, -200.9), ("tower_north", 240.8, -227.9), ("tower_slim", 255.8, -187.2), ("tower_slim", 262.0, -172.1), ("tower_big", 264.6, -160.3), ("pole_banded", 267.0, -151.5), ("pole_steps", 236.2, -199.3)):
    put(name, *F(u, v), HU(.3, .95))
put("hut_brick", *F(241.7, -202.9), HU(.25, -.97))
put("tank_yard", *F(234.9, -204.7), HU(.5, -.86))
put("post_meter", *F(229.6, -199.0), HU(.6, -.8))
put("post_meter", *F(239.4, -208.6), HU(.6, -.8))
for p, u, step in along(F(234.35, -200.65), F(227.65, -196.65), 2.4):
    lay("wall_sheet", p, u, step)
for a, b in (((228.0, -200.35), (224.85, -193.8)), ((237.2, -209.0), (228.0, -200.35))):                   # along the edge of the road (Street View of March 2023)
    for p, u, step in fit(F(*a), F(*b), 2.5):
        lay("fence_section", p, u, step)
put("sign_resalto", *F(81.8, -128.0), PV)
put("sign_peatones_placa", *F(66.9, -123.4), HU(-.85, -.53))                                                # behind the curved stairs (Street View, August 2023)

# ------------------------------------------------------------------------------------------------------------- kerbs and wheel stops
kerbs = 0
FEET = [(F(207.1, -138.4), .3)] + [((-331.0, -29.48), .75), ((-360.49, -11.58), .75), ((-403.31, 14.43), .75)]              # a column of the roof of the car park; columns of the boarding bridges
for name, line in d["tools"]["kerb"].items():
    for a, b in zip(line, line[1:]):
        if math.dist(a, b) < .05:
            continue
        n = ((b[1] - a[1]) / math.dist(a, b), -(b[0] - a[0]) / math.dist(a, b))                       # to the right of a -> b
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if on((m[0] + n[0] * .5, m[1] + n[1] * .5), ("road", "parking")) and not on((m[0] - n[0] * .5, m[1] - n[1] * .5), ("road", "parking")):
            a, b = b, a                                                                              # the road goes on the left
        for p, u, step in fit(a, b, 4.0, 1.0):
            long = step > 1
            c = (p[0] + u[0] * step / 2, p[1] + u[1] * step / 2)
            if on((c[0] + u[1] * .5, c[1] - u[0] * .5), ("road", "parking"), "Relleno"):               # not across a passage; a small filling behind the kerb is none
                continue
            e = (p[0] + u[0] * step, p[1] + u[1] * step)
            if long and any(geom.segment_distance(q, p, e) < r for q, r in FEET):                    # short pieces on both sides of a column
                for q, _, _ in fit(p, e, 1.0):
                    if all(geom.segment_distance(o, q, (q[0] + u[0], q[1] + u[1])) >= r for o, r in FEET):
                        lay("kerb", q, u, 1.0)
                continue
            if long or all(geom.segment_distance(q, p, e) >= r for q, r in FEET):
                lay("kerb_long" if long else "kerb", p, u, step)
                kerbs += 1
stalls = [p for p in d["paint"] if p["kind"] == "stalls" and p["name"].startswith("parqueo")]
for p in stalls:                                                                                      # yellow wheel stops, two to a bay (Street View)
    (t0, s0), (t1, s1) = p["points"]
    long = math.dist((t0, s0), (t1, s1))
    u, n = ((t1 - t0) / long, (s1 - s0) / long), 2 * round(long / p["pitch"])
    for i in range(n):
        m = long * (i + .5) / n
        q = (t0 + u[0] * m - u[1] * .55, s0 + u[1] * m + u[0] * .55)
        if all(math.dist(q, F(*o[:2])) > .85 for o in ORANGE):                                            # none where a lamp post stands between two bays
            put("wheel_stop", *q, H(-u[1], u[0]))


# ------------------------------------------------------------------------------------------------------------------------- hedges
def hedge(names, points, step=2.0, inset=0.0):
    """Hedge pieces along a line (t, s); inset > 0 moves it to the left."""
    if inset:
        points = geom.offset(points, inset)
    for a, b in zip(points, points[1:]):
        for p, u, long in along(a, b, step):
            c = (p[0] + u[0] * long / 2, p[1] + u[1] * long / 2)
            if not on(c) and long > .8 and all(math.dist(c, q) > 1.35 for q in POSTS) and geom.segment_distance(c, *BOARD) > 1.6 and all(geom.outline_distance(c, o["outline"]) > .95 for o in d["buildings"]):
                own(names[rnd.randrange(len(names))], *p, H(*u), **tilt(p, u, 2.0))


POSTS = [F(*q[:2]) for q in DOUBLE + MEDIAN + SINGLE + LAMP_ROAD + ORANGE] + [tuple(q[:2]) for q in GARDEN + POLES + POLES_G] + [F(197.2, -184.5)] + [tuple(o["ts"]) for o in objects if o["model"].startswith(("pole_", "obelisk", "sign_", "board_"))]
BOARD = (F(243.15, -143.15), F(237.65, -132.25))                                                       # row of posts of the advertising board
YELLOW, GREEN = ("Seto_Amarillo_A", "Seto_Amarillo_B"), ("Seto_Verde",)
FF = lambda *q: [F(*x) for x in q]
before = len(raw)
hedge(YELLOW, FF((60.4, -163.9), (60.4, -153.5)))                                                              # access island (Street View): towards the lane of the gate only at both ends
hedge(YELLOW, FF((63.1, -136.6), (63.8, -133.1), (65.0, -131.8)))
hedge(YELLOW, FF((66.7, -131.1), (68.1, -130.5), (69.8, -129.9), (71.8, -129.5)))                              # round the inner side of the curved stairs, with a gap at their foot
hedge(YELLOW, FF((65.2, -163.0), (65.2, -145.6), (66.0, -141.2), (68.2, -136.2), (72.2, -132.6), (77.6, -130.0)))
hedge(YELLOW, FF((73.4, -127.8), (81.2, -127.8)))                                                              # at the foot of the raised pavement
for _ in range(45 - (len(raw) - before)):                                                                      # these hedges were 45 pieces: the same random numbers are used up, so that the parked cars stay as checked
    rnd.randrange(2)
hedge(YELLOW, FF((206.2, -127.2), (210.4, -129.2), (215.4, -132.3), (220.4, -135.5), (225.4, -138.4), (230.4, -141.1), (233.9, -143.0), (236.9, -143.9), (239.4, -144.0), (241.3, -143.0), (242.3, -141.2)))      # lawn by the taxis, inside its kerb (Street View)
hedge(YELLOW, FF((242.6, -140.2), (244.6, -135.8), (246.4, -131.6)))
hedge(YELLOW, FF((207.4, -122.9), (218.6, -122.9)))
hedge(YELLOW, FF((221.4, -122.9), (231.4, -122.9), (232.4, -124.4), (229.6, -125.6), (225.4, -125.0)))
hedge(YELLOW, FF((192.0, -185.6), (195.0, -184.7), (201.8, -182.7)))                            # lawn between the two roads
hedge(YELLOW, FF((156.6, -191.2), (163.2, -189.6)))
hedge(YELLOW, FF((253.2, -107.9), (254.8, -105.6), (256.0, -101.7), (257.0, -96.0), (258.5, -90.2)))            # access road: corner of the lane of the taxis and way to gate A1 (Street View of August 2023)
hedge(YELLOW, FF((263.25, -66.6), (262.05, -72.2), (261.55, -75.6)))
for a, b in (((261.45, -63.72), (262.75, -64.72)), ((262.75, -64.72), (263.25, -66.6))):                                          # round the corner of gate A1, beside the brick wall: nearer to it than hedge() allows
    for p, u, _ in along(F(*a), F(*b), 2.0):
        own(YELLOW[rnd.randrange(2)], *p, H(*u), **tilt(p, u, 2.0))
for p, u, _ in along(F(260.42, -69.4), F(260.42, -77.6), 2.0):                                        # the high green one behind the wire, against the wall of the cargo building
    own("Seto_Verde", *p, H(*u), **tilt(p, u, 2.0))
put("yucca", *F(262.45, -53.75), PV, joins=["Porton_A1"])                                           # its leaves brush the wall of the gate, as on the picture
hedge(YELLOW, FF((209.8, -202.5), (213.6, -202.5), (216.5, -202.7), (218.7, -203.7), (222.9, -207.4), (227.0, -210.8), (230.7, -214.1), (234.8, -217.4)))      # north road, side of the yard (March 2023)
for a, b in ((117.5, 120.0), (124.0, 126.5)):                                                          # both sides of the way from the crossing to the car park
    hedge(YELLOW, FF((a, -135.95), (b, -135.95)))
hedge(GREEN, FF((168.2, -189.2), (173.2, -189.0), (179.2, -187.5)))

# ------------------------------------------------------------------------------------------------------------------- palms and trees
MED = ("Palma_Media_A", "Palma_Media_B")
for u, v, m in ((62.6, -161.6, 0), (62.7, -157.2, 1), (62.7, -146.2, 1), (63.2, -139.6, 0)):                   # access island: the one at v -151 of Street View 2023 is gone on the satellite, a lamp stands there
    own(MED[m], *F(u, v), rnd.randrange(360))
own("Palma_Alta_A", *F(72.7, -131.0), 40)                                                                      # the tall one before the end of the raised walkway
for q, m in (((191.1, -184.2), "Palma_Alta_B"), ((179.2, -186.2), "Palma_Media_A"), ((173.1, -187.2), "Palma_Media_B"), ((168.9, -187.4), "Palma_Media_A"), ((185.0, -186.2), "Palma_Joven"), ((141.2, -187.6), "Palma_Media_A"),
             ((24.6, -139.4), "Palma_Media_B"), ((34.5, -139.6), "Palma_Media_A")):
    own(m, *F(*q), rnd.randrange(360))
K_E = d["tools"]["kerb"]["via sur oriente"] + [F(*q) for q in ((293, -33.4), (305, -17), (317, -2), (331, 13.8))]
K_E = max((geom.offset(K_E, 1.5), geom.offset(K_E, -1.5)), key=lambda l: UV(*l[8])[0])                  # behind the kerb, on the side away from the terminal


def rooted(q, gap=.95, limit=3.0):
    """A trunk stands in the ground: out of roads, bays and pavements and at least `gap` from their edges."""
    start = q
    for _ in range(4):
        for n, use, o, holes in paved:
            if use not in ("road", "parking", "walkway", "taxiway", "apron") or any(geom.inside(q, h) for h in holes):
                continue
            e, a, b = min((geom.segment_distance(q, a, b), a, b) for a, b in zip(o, o[1:] + o[:1]))
            within = geom.inside(q, o)
            if not within and e >= gap - .005 or e < 1e-6:
                continue
            k = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
            c = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)                                      # nearest point of the edge
            m = -gap / e if within else gap / e
            q = (c[0] + (q[0] - c[0]) * m, c[1] + (q[1] - c[1]) * m)
    if math.dist(q, start) > .05:
        print(f"      tree moved {math.dist(q, start):.1f} m to stand in earth: uv {UV(*start)[0]:.1f}, {UV(*start)[1]:.1f}" + ("  TOO FAR" if math.dist(q, start) > limit else ""))
    return q


def foot(q):
    """Nearest point of the line of the palms to the crown q."""
    best = None
    for a, b in zip(K_E, K_E[1:]):
        w = (b[0] - a[0], b[1] - a[1])
        k = min(max(((q[0] - a[0]) * w[0] + (q[1] - a[1]) * w[1]) / (w[0] ** 2 + w[1] ** 2), 0), 1)
        c = (a[0] + w[0] * k, a[1] + w[1] * k)
        if best is None or math.dist(c, q) < math.dist(best, q):
            best = c
    return best


for i, (u, v) in enumerate(((236.3, -178.7), (240.8, -173.8), (243.7, -170.7), (247.4, -166.6), (250.4, -162.8), (255.3, -154.6), (257.3, -151.0), (260.0, -146.9), (264.1, -137.9), (267.1, -129.8), (268.3, -122.9), (269.6, -113.4),
                            (280.6, -58.7), (284.6, -50.9), (287.0, -46.6), (291.1, -38.2), (295.6, -33.2), (298.1, -28.2), (303.0, -22.8), (309.7, -15.9), (313.4, -12.2), (317.4, -7.4), (327.4, -0.9), (336.1, 11.8), (342.6, 18.8))):      # Street View north of v -110, crowns of the satellite south of it
    q = rooted(foot(F(u, v)) if v < -35 else F(u, v))
    own(("Palma_Alta_A", "Palma_Media_B", "Palma_Alta_B", "Palma_Media_A")[i % 4], *q, rnd.randrange(360))
TREES = [  # (u, v, kind), crown for crown
    (157.2, -188.6, "Ficus_A"), (138.6, -187.0, "Oscuro_B"), (138.0, -193.6, "Abierto_B"), (194.4, -183.4, "Abierto_A"), (161.6, -186.6, "Arbusto"), (176.4, -185.4, "Arbusto"),
    (77.9, -188.6, "Oscuro_A"), (87.1, -195.0, "Oscuro_B"), (92.9, -187.4, "Ficus_A"), (97.1, -196.4, "Oscuro_B"), (100.6, -185.6, "Ficus_B"), (124.3, -198.6, "Oscuro_A"), (131.4, -191.6, "Oscuro_A"), (120.0, -192.6, "Ficus_B"),
    (82.9, -200.7, "Oscuro_B"), (74.3, -196.4, "Ficus_B"), (69.6, -185.8, "Ficus_B"), (47.6, -186.4, "Oscuro_B"), (110.6, -186.4, "Abierto_B"),
    (43.7, -132.0, "Ficus_A"), (46.4, -147.4, "Ficus_B"), (48.0, -154.4, "Oscuro_B"), (25.7, -127.4, "Abierto_B"), (34.6, -127.4, "Abierto_B"), (223.0, -154.8, "Oscuro_A"), (232.6, -154.0, "Ficus_A"),
    (228.6, -128.5, "Ficus_B"), (244.6, -128.7, "Oscuro_B"), (239.3, -108.7, "Oscuro_A"), (252.6, -85.0, "Ficus_A"),
    (264.0, -136.6, "Abierto_A"), (261.6, -143.4, "Ficus_B"), (268.0, -123.4, "Oscuro_B"), (275.4, -94.6, "Oscuro_B"), (278.0, -86.5, "Oscuro_A"), (280.4, -79.0, "Ficus_A"), (282.8, -71.0, "Oscuro_B"), (285.6, -63.5, "Ficus_B"),      # east verge of the access road
    (274.6, -31.0, "Ficus_A"), (285.0, -12.6, "Oscuro_B"), (295.1, -4.3, "Oscuro_B"), (301.6, 1.8, "Ficus_B"), (305.4, -29.8, "Ficus_B"), (-32.0, -157.0, "Oscuro_A"), (-24.0, -164.0, "Ficus_B"), (-2.0, -166.0, "Ficus_B"), (9.0, -172.4, "Oscuro_B"), (30.0, -178.0, "Oscuro_A")]
for u, v, m in TREES:
    own(m, *rooted(F(u, v)), rnd.randrange(360))
for t_, s_, m, h in ((-496.0, -111.35, "Abierto_B", 70), (-502.5, -100.3, "Abierto_B", 200), (-520.0, -114.23, "Abierto_A", 310)):      # exit and lane of the yard of the taxis: crowns of the satellite, trunks in the middle of their strips of earth
    own(m, t_, s_, h)
# foot of the tower and first mast (V2, 289.2-292.2 s, six frames with solved cameras)
own("Arbusto_Torre", *rooted(F(8.0, -72.3)), 40)
for u in (13.9, 15.8, 17.7, 19.4):
    for v in (-62.95, -65.3):                                                                          # the mast rises out of the hedge
        own("Seto_Verde", *F(u, v), PU, joins=["mastil 1"])
put("sign_small", *F(9.9, -76.5), PV)
put("sign_small", *F(-11.7, -79.5), PV)
put("cabinet_white", *F(15.1, -79.8), PV)
own("Mango", *F(260.52, -67.4), PV)
own("Palma_Baja", *F(258.6, -63.5), PV)                                                                # behind the brick wall of gate A1, its crown over the corner of the roof (Street View of August 2023)
for u, v in ((223.3, -134.0), (216.0, -129.5)):                                                   # the two dark spots of the satellite
    own("Conifera", *F(u, v), rnd.randrange(360))
for t, s, m in ((-309, -87, "Oscuro_B"), (-306, -73.6, "Ficus_B"), (-296.6, -82, "Ficus_B"), (-295, -91.4, "Abierto_B"), (-281.9, -86.4, "Ficus_B"), (-313, -104, "Oscuro_B"), (-297, -123.4, "Oscuro_B"),        # garden of the tower
                (-224, -390, "Oscuro_A"), (-217, -399, "Ficus_B"), (-236, -369, "Ficus_B"), (-230, -311, "Ficus_B"), (-248, -385, "Ficus_B"), (-241, -396, "Oscuro_B"), (-229, -402, "Oscuro_B")):                       # north of the fire station
    own(m, *rooted((t, s)), rnd.randrange(360))
for t, s, m in ((-330.6, -262, "Oscuro_A"), (-331.0, -250, "Oscuro_B"), (-330.4, -238, "Oscuro_A"), (-331.0, -226, "Ficus_A"), (-330.0, -214, "Oscuro_B"), (-330.6, -202, "Oscuro_A"), (-329.6, -190, "Oscuro_B"),
                (-329.0, -178, "Oscuro_A"), (-324.0, -166, "Oscuro_B"), (-321.0, -154, "Ficus_A")):               # the dark band behind the hangars (video of 22 December 2026)
    own(m, *rooted((t, s)), rnd.randrange(360))

for t, s, m in ((130.4, -297, "Ficus_B"), (130.4, -283, "Oscuro_A"), (130.4, -258, "Abierto_B"), (130.4, -217, "Oscuro_B"), (130.4, -204, "Ficus_B"), (130.4, -191, "Ficus_B"), (130.4, -173, "Oscuro_B"), (130.4, -158, "Abierto_B"), (130.4, -139, "Ficus_B"),       # verge of the western road
                (125.4, -135, "Abierto_B"), (125.4, -121, "Ficus_B"), (125.0, -90, "Abierto_B"), (125.6, 32, "Oscuro_B"), (124.4, 100, "Ficus_B"), (122.6, 108, "Oscuro_B"), (124.4, 118, "Abierto_B"), (123.6, 135, "Ficus_B"), (123.6, 145, "Oscuro_B"),
                (96.0, -422.4, "Oscuro_B"), (105.0, -411.4, "Oscuro_A"), (105.4, -402.6, "Ficus_B"), (81.6, -486.6, "Oscuro_B"), (81.8, -476.6, "Arbusto"), (87.0, -455.4, "Arbusto")):
    own(m, *rooted((t, s)), rnd.randrange(360))

# ------------------------------------------------------------------------------------------------------- navigation aids and wind socks
# X-Plane draws the localizer and the glide-path mast by itself, out of its library, where the navigation data of the computer have them. Its mast stood in front of the lamps of the PAPI (captures 94, 100, 110 and
# 111 of the owner): INSTEAD replaces that model, and hides it here. Ours stands where the real one does: white base on the satellite, 38 m before the row of the PAPI, between its two outer lamps, 63 m from the centre line.
# The localizer stays the one of X-Plane; ours (objects/loc_array.py) is in the folder for a simulator that draws none.
put("nav_shelter", 69.6, 786.8, EAST)
put("gp_mast", 60.9, 787.5, H(0, 1))
INSTEAD = [dict(path="lib/airport/NAVAIDS/glideslope.obj", model="gp_elsewhere", hide_km=12)]
SOCKS = [[-72.6, -928.0], [69.7, 767.5], [-312.0, -115.0]]

# white blocks at the open side of the yard of the works, seven in a row on the satellite
for t, s, dt, ds in ((-150.7, 629.1, .33, .94), (-149.3, 633.5, .3, .95), (-148.5, 637.3, .17, .98), (-148.1, 640.8, .05, 1), (-148.25, 644.4, -.1, .99), (-150.4, 655.9, -.68, .73), (-152.2, 657.9, -.62, .78)):
    put("block_white", t, s, H(dt, ds))

# ----------------------------------------------------------------------------------------- equipment of the apron (videos of December 2026)
GATE = {1: 32.2, 2: 73.0, 3: 115.0, 4: 156.8, 5: 211.9}
eq = lambda name, u, v, a, b, glass=False: own(name, *F(u, v), HU(a, b) + rnd.uniform(-2, 2), glass)
eq("Planta", GATE[1] + 10.6, -50.4, 0, 1)
eq("Tractor", GATE[1] + 14.0, -47.6, 0, 1, True)
eq("Carro", GATE[1] + 14.0, -51.8, 0, 1)
eq("Escalera", GATE[2] + 11.4, -50.0, 0, 1)
eq("Banda", GATE[2] + 15.0, -50.0, 0, 1)
eq("Pushback", GATE[3] + 11.4, -50.2, 0, 1, True)
eq("Barra_Remolque", GATE[3] + 14.6, -49.6, 0, 1)
eq("Planta", GATE[3] + 17.4, -50.4, 0, 1)
eq("Tractor", GATE[4] + 11.6, -47.0, 0, 1, True)
eq("Carro", GATE[4] + 11.6, -51.2, 0, 1)
eq("Carro", GATE[4] + 14.4, -50.8, 0, 1)
eq("Banda", GATE[5] + 11.4, -49.6, 0, 1)
eq("Planta", GATE[5] + 14.8, -50.4, 0, 1)
for g in GATE.values():                                                                              # orange cones with a white band; none on the left of the aircraft, where the bridge rolls
    for du, dv in ((-4.6, -49.6), (4.4, -49.6), (6.6, -45.6)):
        turn = rnd.randrange(360)                                                                    # drawn also for the one left out: the cars parked further on come from the same sequence
        if du > 0:
            own("Cono", *F(g + du, dv), turn)
# yard of the ground equipment, east of the apron, spot by spot on the satellite
for u, v, name, a, b in ((256.6, -15.6, "Planta", 0, 1), (259.6, -15.4, "Planta", 0, 1), (262.6, -15.6, "Tractor", 0, 1), (271.4, -17.2, "Barra_Remolque", 1, 0), (271.5, -16.1, "Barra_Remolque", 1, 0), (271.4, -15.0, "Barra_Remolque", 1, 0), (272.0, -12.8, "Planta", 1, 0),
                         (258.0, -1.2, "Carro", 1, 0), (262.4, -1.25, "Carro", 1, 0), (266.8, -1.2, "Carro", 1, 0), (272.4, -1.2, "Carro", 1, 0), (269.0, 2.4, "Carro", 1, 0), (273.4, 1.9, "Carro", 1, 0),
                         (269.5, 7.3, "Remolcador", -1, 0), (271.2, 10.6, "Escalera", 1, 0), (259.8, 13.4, "Tractor", 0, 1), (264.4, 14.2, "Tractor", 0, 1), (267.6, 17.0, "Carro", 1, 0),
                         *[(261.8, 29.0 + 4.2 * i, "Carro", 0, 1) for i in range(4)], *[(258.8, 31.0 + 4.2 * i, "Carro", 0, 1) for i in range(3)],
                         # north end of the yard: white covered carts, 3.3 x 1.8 m on the satellite, two units of 2.2 m side by side and a blue tractor
                         (257.5, 44.6, "Carro", 1, 0), (258.8, 47.0, "Carro", 1, 0), (262.3, 50.6, "Carro", 0, 1), (260.1, 50.6, "Carro", 0, 1), (254.4, 49.4, "Tractor", 1, 0),
                         (260.1, 67.2, "Planta", 0, 1), (262.7, 67.2, "Planta", 0, 1), (261.6, 71.8, "Carro", 1, 0), (255.3, 73.3, "Carro", 1, 0), (261.8, 74.7, "Carro", 1, 0), (258.2, 75.4, "Carro", 0, 1),
                         (254.4, 76.6, "Carro", 1, 0), (258.0, 79.1, "Carro", 1, 0), (262.0, 78.9, "Carro", 1, 0), (256.0, 81.6, "Carro", 1, 0), (260.2, 81.6, "Carro", 1, 0)):
    if name == "Remolcador":                                                                          # the one of the simulator: it waits here with its nose to the lane and comes to the gates when it
        TUG = dict(type="pushback", ts=[round(q, 2) for q in F(u, v)], heading_true=round(HU(a, b) % 360, 2), name=name)      # is called (lanes of the service vehicles in layout.py)
        rnd.uniform(-2, 2)                                                                            # drawn all the same: see the cones
        continue
    eq(name, u, v, a, b, name in ("Pushback", "Tractor"))
put("generator_small", *F(GATE[2] + 12.6, -55.2), PV)
put("pickup_ops", *F(49.6, -84.2), MU)                                                                 # beside the white pick-up of the yard. V2 shows it at stand G9, with three cars and people round a business jet
                                                                                                     # that was being attended: without the aircraft they only stand in the way of whoever parks there
put("truck_gcg", *F(47.8, -90.0), MU)                                                                 # in the yard west of the terminal, beside a white pick-up (satellite; V2, 290-298 s)
put("bus_white", *F(53.7, -102.0), PV)                                                                 # V2 shows it waiting at the edge of the lane: it is parked in the yard so that the lane stays free
put("hydrant", *off(F(255.0, -20.6)), MU)
T = "MisterX_Library/Airport/Vehicles/"
C = "MisterX_Library/Vehicles/Cars/"
lib(T + "Trucks/Pickup_White.obj", *F(50.0, -87.5), MU)
lib(T + "Trucks/Van_White.obj", *F(256.4, 14.8), PU)
lib(C + "Toyota_Camry_Silver.obj", *F(268.9, 13.6), PV)
lib(C + "Honda_CR_V_Silver.obj", *F(274.0, 14.2), PV)
for q in ((-129.6, -300.0), (-129.6, -314.0)):
    own("Cono", *q, 0)
put("bins_green", -286.4, -92.6, H(1, .2))
# works of December 2026: red and orange water barriers left on the grass, away from the pavements
for i in range(6):
    lay("barrier_red", (-124.0, -610.0 + 4.0 * i), (0, 1), 3.8)

# ------------------------------------------------------------------------------------------------------------------- cars and taxis
CARS = ["Honda_CR_V_Silver", "Golf_Silver", "Toyota_Camry_Silver", "Dodge_Ram_White", "Toyota_Camry_Blue", "Honda_CR_V_Black", "VW_Jetta_Silver", "Toyota_Camry_Red", "BMW_3_Silver", "Honda_CR_V_Red", "Toyota_Camry_Black", "VW_Jetta_Blue"]
i = 0
for p in [p for p in d["paint"] if p["kind"] == "stalls" and p["depth"] > 3.5]:
    (t0, s0), (t1, s1) = p["points"][0], p["points"][-1]
    long, depth, pitch = math.dist((t0, s0), (t1, s1)), p["depth"], p["pitch"]
    share = .40 if p["name"].startswith("parqueo") else .30
    if pitch < 2.1:
        continue
    u = ((t1 - t0) / long, (s1 - s0) / long)
    n = (-u[1], u[0])                                                                                 # stalls open to the left of their line
    for j in range(round(long / pitch)):
        if rnd.random() < share:
            m = pitch * (j + .5)
            c = (t0 + u[0] * m + n[0] * depth * .52, s0 + u[1] * m + n[1] * depth * .52)
            q = n if rnd.random() < .6 else (-n[0], -n[1])
            lib(f"{C}{CARS[i % len(CARS)]}.obj", *c, H(*q) + rnd.uniform(-2, 2))
            i += 1
for u, v, a, name in ((90.6, -129.4, 1, "Toyota_Camry_Red"), (98.4, -129.5, 1, "Golf_Silver"), (108.6, -129.4, 1, "VW_Jetta_Yellow"), (131.4, -129.5, 1, "Honda_CR_V_Silver"), (139.8, -129.4, 1, "VW_Jetta_Yellow"), (150.2, -129.5, 1, "Dodge_Ram_White"),
                      (161.0, -129.4, 1, "VW_Jetta_Yellow"), (177.6, -129.5, 1, "VW_Jetta_Silver"), (196.8, -112.9, -1, "VW_Jetta_Yellow"), (203.4, -112.9, -1, "VW_Jetta_Yellow"), (210.0, -112.9, -1, "VW_Jetta_Yellow"),
                      (222.0, -147.6, 1, "Toyota_Camry_Black"), (154.2, -199.0, 1, "VW_Jetta_Yellow"), (164.6, -196.2, 1, "VW_Jetta_Yellow"), (173.2, -193.9, 1, "VW_Jetta_Yellow")):
    w = (a, 0) if v > -150 else (a * .97, a * .24)
    lib(f"{C}{name}.obj", *F(u, v), HU(*w) + rnd.uniform(-1.5, 1.5))

# ------------------------------------------------------------------------------------------------------------------------- people
P3, MX = "3D_people_library/", "MisterX_Library/People/"
MAIN = 3.6                                                                                           # floor of the front pavement over the aprons


def person(path, q, heading, floor=None):
    """floor: height of the floor over the aprons, None = on the ground."""
    z = 0 if floor is None else round(floor - ground(*q), 2)
    lib(path + ".obj", *q, heading, **({"agl": z} if z > .02 else {}))


GUIDE = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(PATH)), "marshallers.py"))      # the marshallers that guide the aircraft of the user (`apt.py marshallers`)
for n, g in GATE.items():                                                                            # on the axis, as on V1 (changed on 26 December 2026): between the painted number and the service lane
    x, y = GUIDE["AT"]
    own(f"{GUIDE['NAME'][5:]}_{n}", *F(g + x, -44.3 - y), PV - math.degrees(math.atan2(-x, 50)))
for q, h, m in ((F(42.0, -46.6), PU, "Airport_Worker_1"), (F(82.8, -46.0), MU, "Airport_Worker_2"), (F(125.0, -46.2), PU, "Airport_Worker_3"), (F(166.6, -44.0), PV, "Airport_Worker_4"), (F(222.6, -45.0), MU, "Airport_Worker_1_Ear_Muffs"),
                (F(262.8, -8.6), PU, "Airport_Worker_2"), (F(262.2, 11.3), MU, "Airport_Worker_3")):
    person(MX + m, q, h)
person(P3 + "Ground_crew_with_toolbox", F(86.4, -45.2), PV)
person(P3 + "Ground_crew_with_extinguisher", F(162.2, -47.6), PV)
for u, v, a, m in ((92.0, -124.3, 1, MX + "Man_Suit_1"), (96.4, -125.0, -1, P3 + "woman_black_skirt_walking"), (104.0, -123.9, 1, P3 + "man_walking"), (113.4, -124.8, 0, MX + "Woman_1"), (114.5, -124.4, 1, MX + "Man_Shirt_1"), (127.6, -124.5, -1, P3 + "man_walking_2"),
                   (136.0, -124.6, 0, MX + "Woman_2"), (137.1, -124.8, -1, MX + "Man_Jacket_1"), (146.6, -124.2, 1, P3 + "business_man_walking"), (158.4, -124.6, 0, MX + "Woman_3"), (166.0, -124.3, 1, P3 + "teenager_walking"), (176.4, -124.8, 0, MX + "Man_Shirt_2"),
                   (72.8, -124.6, 1, P3 + "man_walking_3")):
    person(m, F(u, v), HU(a, -.15) if a else MV, MAIN)
# in both halls, on places that the model leaves free (at least half a metre all round). 1.5.0 had nobody inside
for u, v, h, m in ((102.9, -77.55, MV, "Woman_2"), (98.95, -80.3, PV, "Man_Shirt_1"), (98.95, -81.4, PV, "Woman_4"), (98.95, -82.9, PV, "Man_Jacket_1"), (104.2, -91.0, PV, "Woman_3"), (129.8, -90.4, MV, "Man_Shirt_2"),
                   (131.2, -90.6, MV, "Woman_1"), (135.6, -88.4, MV, "Man_Suit_1"), (141.8, -90.2, MV, "Man_Jacket_1"), (143.4, -90.4, MV, "Woman_4"),
                   (104.0, -116.2, PV, "Man_Jacket_1"), (105.2, -116.8, PV, "Woman_1"), (119.0, -116.4, PV, "Man_Shirt_1"), (126.4, -117.8, PV, "Woman_3"), (140.4, -118.2, PV, "Man_Shirt_2"), (146.4, -116.4, PV, "Woman_2"),
                   (165.0, -117.5, PV, "Man_Suit_1"), (178.4, -117.0, MV, "Woman_4")):
    person(MX + m, F(u, v), h, MAIN)
for u, v, a, m in ((132.6, -119.8, 1, "man_walking"), (172.0, -119.0, -1, "teenager_walking"), (126.2, -86.4, 1, "business_man_walking"), (110.6, -88.2, -1, "man_walking_3")):
    person(P3 + m, F(u, v), HU(a, 0), MAIN)
for u, v, m in ((122.0, -139.6, P3 + "man_walking_2"), (121.2, -147.2, P3 + "woman_black_skirt_walking"), (140.6, -161.0, P3 + "man_walking"), (156.6, -182.6, MX + "Woman_4"), (155.4, -182.4, MX + "Man_Shirt_1")):
    person(m, F(u, v), rnd.randrange(360))

# hangars: students and instructor of the flying school along the office wall (videos of September 2023 and January 2025), mechanics at the engines, beside the tug and at the back of three
# hangars. Nobody stands where a wing passes when an aircraft leaves (stands "Hangar ..." of layout.py)
for q, h, m in (((-298.3, -224.75), H(-.2, -1), MX + "Airport_Worker_1"), ((-299.5, -224.6), H(.3, -1), MX + "Airport_Worker_3"), ((-292.0, -221.9), H(-1, -.6), P3 + "commercial_pilot"), ((-310.1, -237.2), H(-1, -.4), P3 + "Ground_crew_with_toolbox"),
                ((-225.2, -277.6), H(1, .2), MX + "Airport_Worker_2"), ((-228.4, -190.9), H(-1, .3), MX + "Airport_Worker_4"), ((-226.8, -172.0), H(-1, .4), MX + "Airport_Worker_3"), ((-227.6, -209.4), H(-1, .2), MX + "Airport_Worker_1_Ear_Muffs")):
    person(m, q, h)

# ----------------------------------------------------------------------------------------- lit signs of the simulator on the real places
# holding points seen on the video of 22 December 2026 (35-17 beside exit A); direction boards deduced from the place of every white board on the satellite
h_a, h_b, h_c, h_d = 294.0, 257.8, 257.4, 249.4
SIGNS = [((-101.2, -627.6), h_a, "{@R}35-17{@L}A"), ((-66.7, -593.3), h_a, "{@L}A{@R}35-17"), ((-104.2, -624.8), h_a + 180, "{@L}A"), ((-69.3, -590.6), h_a + 180, "{@L}A"),
         ((-74.8, -353.6), h_b, "{@R}35-17{@L}B"), ((-74.8, -303.4), h_b, "{@L}B{@R}35-17"), ((-75.4, -64.5), h_c, "{@R}35-17{@L}C"), ((-74.2, -13.6), h_c, "{@L}C{@R}35-17"),
         ((-74.0, 413.2), h_d, "{@R}35-17{@L}D"), ((-73.9, 463.1), h_d, "{@L}D{@R}35-17"),
         ((-36.8, -720.0), NORTH, "{@Y}{^l}A"), ((-34.8, -597.0), SOUTH, "{@Y}A{^r}"), ((-34.5, -394.0), NORTH, "{@Y}{^l}B"), ((-37.3, -274.8), SOUTH, "{@Y}B{^r}"),
         ((-35.0, -102.7), NORTH, "{@Y}{^l}C"), ((-35.0, 16.3), SOUTH, "{@Y}C{^r}"), ((-35.1, 1005.0), NORTH, "{@Y}{^l}A1"),
         ((-83.5, -388.5), NORTH, "{@L}A{@Y}B{^r}"), ((-83.2, -264.8), SOUTH, "{@Y}{^l}B{@L}A"), ((-83.5, -98.2), NORTH, "{@L}A{@Y}C{^r}"), ((-85.1, -14.1), SOUTH, "{@Y}{^l}C{@L}A")]
d["xplane"]["signs"] = [dict(ts=list(q), heading_true=round(h % 360, 1), size=2, text=x) for q, h, x in SIGNS]

# ------------------------------------------------------------------------------------------------------------------------- lights
WHITE, WARM, COOL = [1.0, .96, .88], [1.0, .84, .60], [.94, .97, 1.0]
d["lights"] = []


def light(name, kind, q, model, lamps, z, aim, color, reach, **k):
    d["lights"].append(dict(name=name, kind=kind, ts=[round(q[0], 2), round(q[1], 2)], z=z, aim_ts=[round(aim[0], 2), round(aim[1], 2)], color=color, range_m=reach, mast=model, lamps=[[round(c, 3) for c in x] for x in lamps], **k))


for i, (u, v, a, b) in enumerate(MASTS):
    ring = [(.75 * math.cos(math.radians(x)), .75 * math.sin(math.radians(x)), 21.9) for x in range(0, 181, 30)]
    light(f"mastil {i + 1}", "flood", F(u, v), "mast_apron", ring, 21.9, F(a, b), WHITE, 170, strength=.42)
for i, (u, v, a, b) in enumerate(MASTS_S):
    light(f"mastil sur {i + 1}", "flood", F(u, v), "mast_sur", [(x, .28, 14.7) for x in (-.85, 0, .85)], 14.7, F(a, b), WHITE, 120, strength=.30)
for i, (t, s, a, b) in enumerate(MASTS_H):
    light(f"mastil hangares {i + 1}", "flood", (t, s), "mast_hangar", [(-.45, .25, 10.6), (.45, .25, 10.6)], 10.6, (t + a, s + b), WHITE, 90, strength=.35)
for i, (u, v) in enumerate(DOUBLE):
    light(f"farola doble {i + 1}", "street", F(u, v), "lamp_double", [(-2.23, 0, 9.49), (2.23, 0, 9.49)], 9.5, F(u + 5, v), WARM, 48)
for i, (u, v) in enumerate(MEDIAN):
    light(f"farola avenida {i + 1}", "street", F(u, v), "lamp_double", [(-2.23, 0, 9.49), (2.23, 0, 9.49)], 9.5, F(u + 4.85, v + 1.2), WARM, 48)
for i, (u, v, a, b) in enumerate(LAMP_ROAD):
    light(f"farola via sur {i + 1}", "street", F(u, v), "lamp_road", [(-1.57, 0, 11.59), (1.57, 0, 11.59)], 11.6, F(u + 5 * a, v + 5 * b), WARM, 52)
for i, (u, v, a, b) in enumerate(SINGLE):
    light(f"farola {i + 1}", "street", F(u, v), "lamp_single", [(0, 2.33, 9.49)], 9.5, F(u + 5 * a, v + 5 * b), WARM, 48)
for i, (u, v, w) in enumerate(ORANGE):
    light(f"poste naranja {i + 1}", "street", F(u, v), "post_orange", [(0, .42, 7.79)], 7.8, F(u + (5 if w == 0 else 0), v + 5 * w), COOL, 34)
for i, (t, s) in enumerate(GARDEN):
    light(f"farola jardin {i + 1}", "street", (t, s), "lamp_garden", [(0, 2.03, 9.49)], 9.5, (t + 5, s + 2), WARM, 44)
for i, q in enumerate(POLES):
    light(f"poste {i + 1}", "street", q, "pole_road", [(0, 1.62, 9.22)], 9.2, (q[0] + V[0] * -5, q[1] + V[1] * -5), WARM, 46)
for i, (t, s, a, b) in enumerate(POLES_G):
    light(f"poste loma {i + 1}", "street", (t, s), "pole_road", [(0, 1.62, 9.22)], 9.2, (t + 5 * a, s + 5 * b), WARM, 46)
EXTRA = os.path.join(os.path.dirname(PATH), "tools", "extra.py")                                       # what the buildings bring: moving bridges, beacon, trucks in their bays
d["xplane"].update(beacon=dict(ts=[-286.15, -72.15], z=36.42), tower_view=dict(ts=[-286.5, -74.0], z=32.5), windsocks=SOCKS, taxi_edge_lights=True, raw_objects=raw, trucks=[TUG], instead=INSTEAD)
if os.path.isfile(EXTRA):
    with open(EXTRA, encoding="utf-8") as f:
        exec(compile(f.read(), EXTRA, "exec"))
for o in objects:                                                                                    # the green cloth of gate A1 hangs on these two sections
    if o["model"] == "fence_section" and max(abs(a - b) for a, b in zip(o["ts"], F(260.86, -67.4))) < 2.6:
        o["joins"] = ["Porton_A1"]
    if o["model"] == "fence_brace" and any(math.dist(o["ts"], x["ts"]) < 3 for x in d["lights"]):      # no brace against the foot of a mast
        o["model"] = "fence_section"
d["objects"], d["library_objects"] = objects, library
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, indent=1, ensure_ascii=False)
print(f"OK    {len(objects)} own objects ({k} fence sections, {kerbs} kerbs), {len(library)} library objects, {len(raw)} finished objects, {len(d['lights'])} lights")
