"""Main terminal of Palonegro: front pavement, canopy and façade to the road, check-in hall, west block, departures hall, roofs and the lattice mast.

All in (u, v, z) of common.py. The façade was solved on six Street View pictures of August 2023 (heights +-3 cm, positions +-5 cm between u 70 and 187), the roofs on the
satellite and the tower photo of December 2025, the check-in hall on frames of a traveller's video of about 2024 (+-.15 m across the hall, +-.3 m along it, heights +-.1 m), the other
interiors on the same video by eye (+-3 m). The flights of the screens are those of 25 December 2026. The list of what is supposed is in research/evidence.md. The pier (v > -76.6), the link to it and everything east of u 186.6 are other modules."""
import math
import os

import bpy

import common as c
from aptkit import geom, pieces as pc
from aptkit.mesh import Mesh

Z, F0 = c.MAIN, c.F0
KERB, VF, VG, VR = -127.4, -123.15, -122.45, -109.0                             # kerb, front plane, glazing, rear wall of the hall
U0, U1 = 71.0, 186.6                                                            # ends of the front pavement
HEAD, HIGH, LOW = 6.32, 5.74, 4.24                                              # lintel and the two transoms of the glazing
WU, WS, DU = 56.5, -76.6, 147.6                                                 # west wall, south wall, east wall of the departures hall
VL = -79.7                                                                      # wall of the lower level: under the hall a pavement runs beside the service road
GILL = "/System/Library/Fonts/Supplemental/GillSans.ttc"
GILL = GILL if os.path.exists(GILL) else None
SLAB = "/System/Library/Fonts/Supplemental/Rockwell.ttc"                          # numbers of the doors
SLAB = SLAB if os.path.exists(SLAB) else c.DIN
ROUND = "/System/Library/Fonts/Avenir.ttc"                                       # small print of the plates
ROUND = ROUND if os.path.exists(ROUND) else None

COLS = [(98.08, 98.48), (103.76, 104.55), (110.09, 110.63), (116.2, 116.98), (122.75, 123.35), (128.81, 129.64), (135.48, 135.83), (141.78, 142.11), (148.12, 148.47),
        (154.44, 154.79), (160.76, 161.11), (166.69, 167.12), (173.21, 173.62), (179.69, 180.07), (186.17, 186.55)]
DOORS = {(14, 13): (98.48, 99.95, 101.83, 103.76), (12, 11): (110.63, 112.70, 114.38, 116.2), (10, 9): (123.35, 125.03, 126.72, 128.81), (8, 7): (135.83, 137.86, 139.92, 141.78),
         (6, 5): (148.47, 150.45, 152.45, 154.44), (4, 3): (161.11, 163.0, 165.0, 166.69), (2, 1): (173.62, 175.46, 177.62, 179.69)}
WINDOWS = [(104.55, 106.62, 108.59, 110.09), (116.98, 119.15, 121.05, 122.75), (129.64, 131.53, 133.48, 135.48), (142.11, 144.24, 146.28, 148.12), (154.79, 156.8, 158.8, 160.76),
           (167.12, 168.98, 171.08, 173.21)]
GIRDERS_W = [70.7, 72.4, 75.6, 78.8, 81.95, 85.0, 87.75, 91.55, 94.7, 97.85, 100.9, 104.05, 107.2, 110.37, 113.53, 116.7, 119.9, 123.1, 126.25, 129.3, 133.05, 135.42]
GIRDERS_E = [142.0, 148.3, 154.6, 160.95, 167.24, 173.6, 180.0, 186.1]
CW, CE = 69.0, 187.4                                                            # ends of the canopy sheet and of its pipe
SHEET = [(0, 8.27), (.7, 8.46), (1.35, 8.64), (2.05, 8.79), (2.75, 8.92), (3.4, 9.035), (4.0, 9.135), (4.7, 9.225), (5.35, 9.28), (5.45, 9.285)]            # underside of the canopy: (b, z)
VAULT = [(-122.75, 8.36), (-121, 8.7), (-119.5, 8.95), (-117.6, 9.25), (-115.6, 9.4), (-113.4, 9.42), (-111, 9.25), (-108.8, 8.8), (-107.3, 8.5)]      # top of the hall roof
AXES = [104.1 + 6.32 * k for k in range(13)]                                    # arches of the hall
REAR, EAST_WALL = 110.55, 158.5                                                 # wall behind the desks (distance -v) and its east end, at the first shop
FRONT = 114.50                                                                  # front of the desks: they stand 3.9 m before that wall
PAIR, DESK_W = 2.64, 100.0                                                      # desks: length of a pair, west end
DESK_E = DESK_W + 21 * PAIR
ENDW = 186.26                                                                    # east wall of the hall as seen from inside, 4 cm before the one of the shell
WEST_ROOF = [(-112.0, 14.55), (-110.3, 14.52), (-102, 14.4), (-94, 14.0), (-86, 13.3), (-80, 12.6), (WS, 12.0)]
DEP_ROOF = [(-98.8, 13.35), (-89.2, 12.75), (WS, 11.9)]
# apron side, on two frames of V3 (0:03 and 0:10, cameras solved on the pier and the joints of the apron; +-.3 m along the wall, +-.1 m in height) and V2 (294 s): a rounded grey eave and under it one strip of
# dark glass. Its front lies 1.4 m before the glass, also on the satellite. The lower edge of the glass is hidden from the apron; seen from inside it lies 3.7 m over the floor (V4, 547 s)
EAVE = [(0, 10.65), (.45, 10.70), (.88, 10.90), (1.20, 11.22), (1.38, 11.56), (1.37, 11.80), (1.20, 11.93)]
PANES = [57.7, 60.9, 64.07, 67.3, 70.5, 73.5, 76.7, 80.0, 83.5, 86.8, 88.7, 90.0, 93.2, 96.4, 99.6, 101.6, 102.9, 106.4, 109.7, 113.0, 116.4, 119.7, 123.1, 126.8, 129.5, 132.4, 134.0, 135.4, 138.5, 141.4,
         142.35, 145.1]
SILL, ROWS = 7.35, (8.11, 8.87, 9.63)                                           # lower edge and transoms; the ceiling of the hall meets the last one
OFFICES = 88.7                                                                  # the panes west of here belong to the offices, which are not modelled
VI = -91.9                                                                      # inner wall of the departures hall, 15 m from the windows
SOUTH_DOORS = [(100.1, 102.0, Z, 6.20), (105.0, 109.9, Z, 6.80), (124.6, 129.2, Z, 6.80)]          # ways to the hall of the pier: door 7 and the glazed bay beside it are on V4, the third is supposed
WHITE_PANE = (126.8, 129.5)
# bands of the sheets of the west block, read on the satellite: the grey ones are dirty, 2 to 4 m wide
BANDS = [(59.6, 62.4), (63.75, 64.55), (67.8, 69.75), (70.9, 72.85), (74.85, 78.75), (81.2, 83.6), (87.2, 89.7)]

under = lambda b: at(SHEET, b)
iv = lambda p, q: (-q, -p)                                                      # interval of u -> interval of a on a wall that looks at the road


def at(profile, v):
    """Height of a roof profile [(v, z), ...] at v."""
    for (v0, z0), (v1, z1) in zip(profile, profile[1:]):
        if v0 <= v <= v1:
            return z0 + (z1 - z0) * (v - v0) / (v1 - v0)
    return profile[0][1] if v < profile[0][0] else profile[-1][1]


# ---------------------------------------------------------------------------------- small helpers
DADO = 1.80                                                                     # top of the olive-grey base of the lower level (V2: 1.6-1.9)


def low_wall(f, a0, a1, top, doors=(), thickness=.22, base="dado_olive", over="wall_white"):
    """Wall of the lower level from the ground up: olive-grey base, white above; doors = [(a0, a1, height), ...]."""
    g, cuts = -thickness, [a0, *(x for d in sorted(doors) for x in d[:2]), a1]
    for x, y in zip(cuts[::2], cuts[1::2]):
        f.panel(x, y, F0, DADO, 0, base)
        f.face([(y, g, F0), (x, g, F0), (x, g, DADO), (y, g, DADO)], base)
        f.face([(x, g, F0), (x, 0, F0), (x, 0, DADO), (x, g, DADO)], base)
        f.face([(y, 0, F0), (y, g, F0), (y, g, DADO), (y, 0, DADO)], base)
    pc.wall(f, a0, a1, DADO, top, over, [(x, y, DADO, h) for x, y, h in doors], thickness)


def up(f, a0, a1, b0, b1, z, mat):
    f.face([(a0, b1, z), (a1, b1, z), (a1, b0, z), (a0, b0, z)], mat)


def down(f, a0, a1, b0, b1, z, mat):
    f.face([(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)], mat)


def skin(f, a0, a1, profile, mat, top=True):
    """Curved sheet over a profile [(b, z), ...] with growing b, seen from above or from below."""
    for (b0, z0), (b1, z1) in zip(profile, profile[1:]):
        q = [(a0, b1, z1), (a1, b1, z1), (a1, b0, z0), (a0, b0, z0)]
        f.face(q if top else q[::-1], mat)


def rib(f, a, w, h, profile, mat, sides=True):
    """Bar of section w x h hanging under a profile."""
    p, a0, a1 = profile, a - w / 2, a + w / 2
    for (b0, z0), (b1, z1) in zip(p, p[1:]):
        f.face([(a0, b0, z0 - h), (a1, b0, z0 - h), (a1, b1, z1 - h), (a0, b1, z1 - h)], mat)
        if sides:
            f.face([(a0, b0, z0 - h), (a0, b1, z1 - h), (a0, b1, z1), (a0, b0, z0)], mat)
            f.face([(a1, b1, z1 - h), (a1, b0, z0 - h), (a1, b0, z0), (a1, b1, z1)], mat)


def halved(s, holes):
    """(outline with the two ends of the cut, [lower part, upper part]) of a counter-clockwise outline cut through its round holes, which come from left to right."""
    if not holes:
        return s, [s]
    ends = []
    for (b, z, _), side in ((holes[0], -1), (holes[-1], 1)):
        hits = []
        for i, (p, q) in enumerate(zip(s, s[1:] + s[:1])):
            if (p[1] > z) != (q[1] > z):
                x = p[0] + (q[0] - p[0]) * ((z - p[1]) / (q[1] - p[1]))
                if (x - b) * side > 0:
                    hits.append((abs(x - b), i, (x, z)))
        ends.append(min(hits)[1:])
    (i, left), (j, right) = ends
    n, arc = len(s), lambda b, z, r, ks: [(b + r * math.cos(k * math.pi / 6), z + r * math.sin(k * math.pi / 6)) for k in ks]
    walk = lambda a, b: [s[k % n] for k in range(a + 1, (b if b > a else b + n) + 1)] if a != b else []
    lower, upper = walk(i, j), walk(j, i)
    below = [left] + lower + [right] + [q for h in holes[::-1] for q in arc(*h, range(12, 5, -1))]
    above = [right] + upper + [left] + [q for h in holes for q in arc(*h, range(6, -1, -1))]
    return [left] + lower + [right] + upper, [below, above]


def plate(f, a, w, outline, mat, holes=(), skip=lambda p, q: False, ring=.0):
    """Upright plate of thickness w across the façade with real round holes: outline [(b, z), ...], holes [(b, z, radius), ...].
    Each side is two faces that meet in a cut through the middle of the holes. Free triangles between holes and outline were needles: in the simulator some took another light and some were missing (capture 95 of 1.4.0)."""
    a0, a1, holes = a - w / 2, a + w / 2, sorted(holes)
    s, halves = halved(geom.ccw(outline), holes)
    loops = [[(b + r * math.cos(k * math.pi / 6), z + r * math.sin(k * math.pi / 6)) for k in range(12)] for b, z, r in holes]
    for part in halves:
        f.face([(a0, *q) for q in part], mat)
        f.face([(a1, *q) for q in part][::-1], mat)
    for loop in [s] + [h[::-1] for h in loops]:
        for p, q in zip(loop, loop[1:] + loop[:1]):
            if not (loop is s and skip(p, q)):
                f.face([(a0, *p), (a1, *p), (a1, *q), (a0, *q)], mat)
    if ring:                                                                    # welded collar round every hole
        for (b, z, r), h in zip(holes, loops):
            o = [(b + (x - b) * (r + .03) / r, z + (y - z) * (r + .03) / r) for x, y in h]
            for i in range(12):
                j = (i + 1) % 12
                for x, y, k in ((a1, a1 + ring, 1), (a0, a0 - ring, -1)):
                    faces = [[(y, *h[i]), (y, *o[i]), (y, *o[j]), (y, *h[j])], [(x, *o[i]), (x, *o[j]), (y, *o[j]), (y, *o[i])], [(x, *h[j]), (x, *h[i]), (y, *h[i]), (y, *h[j])]]
                    for q in faces:
                        f.face(q[::-1] if k > 0 else q, mat)


def letters(f, body, a, base, cap, width, mat, b=0.0, depth=.03, font=GILL, resolution=3, bold=0.0):
    """Raised letters from their left end `a`, with the height of a capital and the total width that were measured on the photo."""
    def shape(text):
        k = bpy.data.curves.new("letters", "FONT")
        k.body, k.size, k.align_x, k.align_y, k.extrude, k.resolution_u, k.offset = text, 1.0, "LEFT", "TOP_BASELINE", depth / 2, resolution, bold
        if font:
            k.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new("letters", k)
        me = bpy.data.meshes.new_from_object(o)
        out = [tuple(v.co) for v in me.vertices], [(tuple(p.vertices), p.normal.z) for p in me.polygons]
        bpy.data.objects.remove(o), bpy.data.curves.remove(k), bpy.data.meshes.remove(me)
        return out
    sy = cap / max(y for _, y, _ in shape("H")[0])
    co, faces = shape(body)
    x0, x1 = min(p[0] for p in co), max(p[0] for p in co)
    sx = width / (x1 - x0) if width else sy
    for ids, n in faces:
        if n > -.9:
            f.face([(a + (co[i][0] - x0) * sx, b + co[i][2] + depth / 2, base + co[i][1] * sy) for i in ids], mat)


def words(f, body, size, a, z, mat, b=0.0, depth=0.0, **k):
    f.text(body, size, a, z, mat, b, depth, bold=.010, **k)


def disc(f, a, z, r, mat, b=.012, n=14):
    f.face([(a + r * math.cos(2 * math.pi * k / n), b, z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], mat)


# ---------------------------------------------------------------------------------- front pavement
def pavement(m):
    """Slab closed down to the foundations: the ground falls two metres towards the west, where the pavement becomes a raised walkway, a landing on a
    deep edge beam with a curved flight of stairs (front_stairs)."""
    E = 72.0                                                                    # west end of the wall under the walkway
    c.ubox(m, E, U1, KERB + .10, VF + .3, F0, 3.44, "walk_wall")
    # below the landing and the corner of the building the lower level is open as far as the end of the wall under the walkway (Street View, August 2023: its back wall is seen through)
    c.ubox(m, 70.9, E + .02, VF, VF + .30, 2.88, 3.45, "wall_white")
    w = c.west(m, E)
    pc.wall(w, VF + .28, -108.45, F0, 3.30, "wall_white", thickness=.25)
    w.box(VF + .28, -108.72, -.01, .02, F0, 1.40, "base_dark")
    down(c.apron(m, 0), 70.9, E + .02, VF + .28, -108.7, 2.92, "soffit")
    c.ubox(m, U0, 88.0, KERB, KERB + .38, 3.40, Z, "granite_edge", "granite_grey")
    c.ubox(m, 88.0, 184.27, KERB, KERB + .38, 3.40, Z, "kerb_face", "granite_grey")
    c.ubox(m, 88.0, 184.27, KERB, KERB + .12, F0, 3.42, "kerb_face")
    c.ubox(m, 88.0, 131.0, KERB - .15, KERB + .02, F0, 3.465, "concrete_light")      # light concrete foot of the kerb where the road is lower
    c.ubox(m, U0, E + .02, KERB + .38, VF, 3.30, Z - .02, "walk_wall")
    c.ubox(m, U0, U0 + .30, KERB, VF, 2.88, 3.42, "walk_wall")                    # edge beam of the landing
    c.ubox(m, U0 + .30, E + .02, KERB, KERB + .30, 2.88, 3.42, "walk_wall")
    tile = lambda u0, u1, v0, v1, mat: m.flat(c.FF((u0, v0), (u1, v0), (u1, v1), (u0, v1)), Z, mat)
    k = KERB + .38
    c.ubox(m, U0, U0 + .30, k, VF, 3.40, Z, "granite_edge", "granite_grey")
    for u0, u1, mat in ((U0 + .30, 86.9, "terrazzo"), (86.9, 88.1, "band_dark"), (88.1, 133.28, "terrazzo"), (133.28, 133.50, "band_dark"),
                        (133.50, 133.60, "strip_grey"), (133.60, 135.20, "band_dark"), (135.20, 184.27, "terrazzo")):
        tile(u0, u1, k, VF, mat)
    c.ubox(m, 184.27, U1, -125.6, VF, 3.40, Z, "walk_wall", "terrazzo")
    # ramp for wheelchairs, blue with an orange border on three sides
    for u0, u1 in ((184.27, 184.72), (186.18, U1)):
        c.ubox(m, u0, u1, -127.15, -125.6, F0, Z, "kerb_face", "ramp_orange")
        c.ubox(m, u0, u1, KERB, -127.15, F0, Z, "kerb_face", "granite_grey")
    c.ubox(m, 184.72, 186.18, -126.03, -125.6, 3.40, Z, "ramp_orange")
    f = c.land(m, 0)
    f.extrude([(126.03, F0), (127.4, F0), (127.4, 3.47), (126.03, 3.60)], -186.18, -184.72, "kerb_face")
    zr = lambda b: 3.60 - .13 * (b - 126.03) / 1.37
    f.face([(-186.16, 127.385, zr(127.385) + .004), (-184.74, 127.385, zr(127.385) + .004), (-184.74, 126.05, zr(126.05) + .004), (-186.16, 126.05, zr(126.05) + .004)], "ramp_blue")

    def stroke(points, w):
        q = lambda x, y: (-185.45 + x * 1.05, 127.17 - y * 1.05, zr(127.17 - y * 1.05) + .008)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
            f.face([q(x0 - nx, y0 - ny), q(x1 - nx, y1 - ny), q(x1 + nx, y1 + ny), q(x0 + nx, y0 + ny)], "ink_white")
    stroke([(-.12, .84), (-.12, .72)], .12)
    stroke([(-.12, .68), (-.06, .37), (.18, .35), (.27, .08), (.36, .10)], .07)
    stroke([(-.10, .54), (.12, .52)], .05)
    stroke([(-.03 + .22 * math.cos(math.radians(x)), .20 + .22 * math.sin(math.radians(x))) for x in range(115, 345, 23)], .055)
    # railing of the raised walkway and of both sides of the head of the stairs: handrail at 1.02 and six bars
    pc.railing(c.land(m, KERB + .14, Z), [(-95.4, 0), (-U0 - .06, 0)], 0, 1.02, "rail_grey", 1.35, BARS)
    w = c.west(m, U0 + .08, Z)
    pc.railing(w, [(KERB + .14, 0), (-126.93, 0)], 0, 1.02, "rail_grey", 1.2, BARS)
    pc.railing(w, [(-124.78, 0), (VF - .04, 0)], 0, 1.02, "rail_grey", 1.2, BARS)


BARS = (.14, .26, .40, .54, .69, .81)


def front_stairs(m):
    """Curved flight from the landing down to the path beside the gate road: white planks on short brackets over one sloping beam, open risers, railing on both sides.
    Plan and steps fitted within 2 cm to a Street View picture of August 2023, its foot to the satellite picture."""
    cu, cv, r0, r1 = 71.5, -136.1, 9.2, 11.4                                    # centre and both edges of the flight
    a0, da, n = math.radians(6.5), math.radians(1.84), 17                       # first nosing, angle of a step, number of risers
    foot = c.ground_uv(65.2, -128.0) + .01
    rise = (Z - foot) / n
    at = lambda r, a: (cu - r * math.sin(a), cv + r * math.cos(a))
    line = lambda a: Z - rise * (a - a0) / da                                   # through the nosings
    ring = lambda p, q, a, b: [at(p, a), at(q, a), at(q, b), at(p, b)]
    head = [at(r0, a0 + .004), at(r1, a0 + .004), (U0 + .02, at(r1, a0)[1] + .06), (U0 + .02, at(r0, a0)[1] - .02)]
    c.uprism(m, head, Z - .07, Z - .003, "facade_white", bottom=True)           # plank level with the landing
    for k in range(1, n):
        a, b, z = a0 + da * (k - 1) - .003, a0 + da * k - .004, Z - rise * k
        c.uprism(m, ring(r0, r1, a, b), z - .065, z, "facade_white", bottom=True)
        x = (a + b) / 2
        c.uprism(m, ring(9.72, 10.30, x - .006, x + .006), z - .34, z - .06, "facade_white")          # bracket
    p, q, t = 9.83, 10.18, .20                                                  # the beam: from behind the edge of the landing into the ground
    k0, k1 = math.asin(.45 / 10.0), a0 + da * (n - .45)
    top = lambda a: min(3.40, line(a) - .28 - rise / 2)
    cuts = [k0 + (k1 - k0) * i / 20 for i in range(21)]
    P = lambda r, a, z: (*c.F(*at(r, a)), z)
    for a, b in zip(cuts, cuts[1:]):
        za, zb = top(a), top(b)
        for face in ([P(p, a, za), P(p, b, zb), P(q, b, zb), P(q, a, za)], [P(p, a, za - t), P(q, a, za - t), P(q, b, zb - t), P(p, b, zb - t)],
                     [P(p, a, za - t), P(p, b, zb - t), P(p, b, zb), P(p, a, za)], [P(q, a, za - t), P(q, a, za), P(q, b, zb), P(q, b, zb - t)]):
            m.face(face, "stair_beam")
    steps = 9                                                                   # railing: straight pieces of two steps
    e0, e1 = a0 - .012, a0 + da * (n - .55)
    for r in (r0 + .06, r1 - .06):
        A = [e0 + (e1 - e0) * i / steps for i in range(steps + 1)]
        z = lambda a: min(Z, line(a))
        for a, b in zip(A, A[1:]):
            for h, w, sides in [(1.0, .026, 8)] + [(h, .012, 5) for h in BARS]:
                c.utube(m, (*at(r, a), z(a) + h), (*at(r, b), z(b) + h), w, "rail_grey", sides)
        for i in range(0, steps + 1, 2):
            a = A[i] + (.03 if i == 0 else 0)
            c.utube(m, (*at(r, a), z(a) - rise * 1.1), (*at(r, a), z(a) + 1.0), .022, "rail_grey", 6)
        c.utube(m, (*at(r, e1), foot - .05), (*at(r, e1), z(e1) + 1.0), .022, "rail_grey", 6)
        h0 = (U0 + .08, at(r, e0)[1])                                           # joint with the railing of the landing
        for h, w, sides in [(1.0, .026, 8)] + [(h, .012, 5) for h in BARS]:
            c.utube(m, (*h0, Z + h + (.02 if h == 1.0 else 0)), (*at(r, e0), Z + h), w, "rail_grey", sides)


# ---------------------------------------------------------------------------------- façade to the road
def glass_strip(g, a0, a1, b=.012):
    g.sheet([(a0, b, 4.84), (a1, b, 4.84), (a1, b, 4.98), (a0, b, 4.98)], "frost")


def glazing(g, marks, glass="glass", strip=True):
    """Window between two columns: marks = u of both ends and of the mullions between them."""
    a0, a1 = iv(marks[0], marks[-1])
    g.panel(a0, a1, Z, HEAD, 0, glass)
    posts = [a0 + .03, *(-u for u in marks[1:-1]), a1 - .03]
    for a in posts:
        g.box(a - .032, a + .032, -.05, .045, Z - .02, HEAD + .01, "metal_white")
    g.box(a0, a1, -.06, .055, Z - .02, 3.73, "strip_grey")
    for z in (LOW, HIGH, HEAD - .03):
        g.box(a0, a1, -.045, .04, z - .03, z + .03, "metal_white")
    if strip:
        glass_strip(g, a0 + .06, a1 - .06)


def door_bay(g, marks, west, east):
    """Two doors with a fixed pane between them. The frameless leaves stand open outwards at a right angle, as in every photo."""
    u0, u1, u2, u3 = marks
    a0, a1 = iv(u0, u3)
    g.panel(a0, a1, 5.86, HEAD, 0, "glass")
    g.box(a0, a1, -.05, .05, 5.78, 5.86, "metal_white")
    g.box(a0, a1, -.045, .04, HEAD - .06, HEAD, "metal_white")
    for u in (u0 + .03, u1, u2, u3 - .03):
        g.box(-u - .032, -u + .032, -.05, .045, 5.86 if u in (u0 + .03, u3 - .03) else Z - .02, HEAD + .01, "metal_white")
    p0, p1 = iv(u1, u2)
    g.panel(p0, p1, Z, 5.80, 0, "glass")
    g.box(p0, p1, -.06, .055, Z - .02, 3.73, "strip_grey")
    g.box(p0, p1, -.045, .04, LOW - .03, LOW + .03, "metal_white")
    glass_strip(g, p0 + .04, p1 - .04)
    for n, side in ((west, 1), (east, 0)):                                        # numbers of 0.32 m against the mullions of the fixed pane
        w = .45 if n > 9 else .24
        a = (p1 - .05 - w - (.10 if n < 10 else 0)) if side else (p0 + .05 + (.10 if n < 10 else 0))
        letters(g, str(n), a, 5.355, .33, w, "ink_orange", .012, .004, SLAB, 3, .030)
    for n, x0, x1 in ((west, u0, u1), (east, u2, u3)):
        w = (x1 - x0) / 2
        g.box(-x1, -x0, -.10, .07, Z - .03, Z + .012, "steel")
        for a, k in ((-x0 - .035, -1), (-x1 + .035, 1)):
            b1 = w - .04
            g.sheet([(a, .02, Z + .03), (a, b1, Z + .03), (a, b1, 5.77), (a, .02, 5.77)], "glass")
            for z in (Z + .02, 5.70):
                g.box(a - .014, a + .014, .015, b1, z, z + .075, "steel")
            g.sheet([(a, .05, 4.84), (a, b1 - .02, 4.84), (a, b1 - .02, 4.98), (a, .05, 4.98)], "frost")
            for s in (-.055, .055):
                g.tube((a + s, b1 - .10, 3.82), (a + s, b1 - .10, 5.18), .015, "steel", 6)
            for z in (4.0, 5.0):
                g.tube((a - .055, b1 - .10, z), (a + .055, b1 - .10, z), .011, "steel", 5)
        a, wide = -(x0 + x1) / 2, min(1.42, x1 - x0 - .06)
        g.box(a - wide / 2, a + wide / 2, -.01, .08, 5.90, 6.19, "white")
        o = a - wide / 2
        words(g, str(n), .28, o + (.17 if n < 10 else .185), 6.045, "ink_orange", .084, font=SLAB, resolution=2)
        g.panel(o + .315, o + .355, 5.95, 6.02, .084, "ink_green")
        disc(g, o + .53, 6.045, .080, "ink_orange", .084)
        disc(g, o + .53, 6.045, .050, "white", .087)
        disc(g, o + .53, 6.045, .026, "ink_orange", .090, 10)
        words(g, "Puerta / Gate", .13, o + wide * .735, 6.045, "ink_pale", .084, stretch=min(1.0, (wide - .74) / .74), resolution=1)


def vent(f, u0, u1, z0=7.57, z1=8.11):
    """Louvre in a real opening of the wall: dark back, light frame, eleven slats."""
    a0, a1 = iv(u0, u1)
    f.box(a0 - .02, a1 + .02, -.17, -.10, z0 - .02, z1 + .02, "louvre_back")
    for x0, x1, y0, y1 in ((a0, a1, z0, z0 + .035), (a0, a1, z1 - .035, z1), (a0, a0 + .035, z0 + .035, z1 - .035), (a1 - .035, a1, z0 + .035, z1 - .035)):
        f.box(x0, x1, -.11, .004, y0, y1, "joint_light")
    n = 11
    for i in range(n):
        z = z0 + .05 + (z1 - z0 - .09) * i / n
        f.sheet([(a0 + .03, -.02, z), (a1 - .03, -.02, z), (a1 - .03, -.075, z + .034), (a0 + .03, -.075, z + .034)], "louvre_dark")


def facade(m):
    f, g = c.land(m, VF), c.land(m, VG)
    bays = [(d[0], d[-1]) for d in DOORS.values()] + [(w[0], w[-1]) for w in WINDOWS] + [(180.07, 186.17), (72.45, 78.5), (79.3, 84.75), (85.65, 87.15)]
    pc.wall(f, -U1, -70.9, 3.45, 6.955, "facade_white", [(*iv(*q), 3.45, HEAD) for q in bays], thickness=.80)
    f.panel(-U1, -70.9, 6.95, 6.98, -.012, "joint_white")                       # faint joint line in the band
    vents = []
    for u0, u1 in zip(GIRDERS_W, GIRDERS_W[1:]):
        if 72.4 <= u0 < 84.9 or u0 >= 97.8:
            vents += [(u0 + .25, (u0 + u1) / 2 - .03), ((u0 + u1) / 2 + .03, u1 - .24)]
    for u0, u1 in zip([135.42] + GIRDERS_E, GIRDERS_E):
        n, x0, x1 = 5, u0 + .25, u1 - .25
        vents += [(x0 + (x1 - x0) * i / n + .02 * (i > 0), x0 + (x1 - x0) * (i + 1) / n - .02 * (i < n - 1)) for i in range(n)]
    pc.wall(f, -U1, -70.9, 6.975, 8.42, "facade_white", [(*iv(*q), 7.57, 8.11) for q in vents], thickness=.25)
    for q in vents:
        vent(f, *q)
    f.box(-135.57, -135.53, -.01, .004, 3.7, 8.3, "strip_grey")                 # expansion joint
    for u0, u1 in COLS + [(70.9, 72.45), (78.5, 79.3), (84.75, 85.34), (87.5, 88.1)]:
        f.box(-u1 - (.013 if u1 < 186 else 0), -u0 + (.013 if u0 > 71 else 0), -.69, .013, 3.45, 4.60, "granite_black")
    for u in (103.64, 110.53, 117.04, 123.0, 129.74, 135.58, 142.0, 148.25, 154.6, 160.95, 166.9, 173.4, 179.9):
        f.box(-u - .065, -u + .065, -.01, .08, 6.37, 6.48, "beige")
    for u in (98.45, 110.60, 116.95, 123.32, 129.61, 142.08, 154.76, 167.09, 180.04):                             # small plates that stand out of the columns
        f.box(-u - .012, -u + .012, -.01, .55, 5.94, 6.25, "door_orange")
        for k in (-1, 1):
            q = c.east(m, u + .0125) if k > 0 else c.west(m, u - .0125)
            v = VF - .28
            for x0, x1, z0, z1 in ((-.20, -.04, 6.05, 6.17), (.02, .21, 6.12, 6.16), (.02, .21, 6.05, 6.08)):
                x = -v if k > 0 else v
                q.panel(x + x0, x + x1, z0, z1, .003, "ink_white")
    f.box(-98.08, -88.1, -.01, .015, 3.55, 3.70, "granite_grey")
    for (west, east), d in DOORS.items():
        door_bay(g, d, west, east)
    for w in WINDOWS:
        glazing(g, w)
    # three panes of coloured glass in the last bay, clear above the high transom
    marks = (180.07, 182.07, 184.15, 186.17)
    g.panel(-186.17, -180.07, HIGH, HEAD, 0, "glass")
    for u0, u1, mat in zip(marks, marks[1:], ("glass_red", "glass_deep_blue", "glass_yellow")):
        g.panel(-u1, -u0, Z, HIGH, 0, mat)
    g.box(-186.17, -180.07, -.045, .04, LOW - .03, LOW + .03, "metal_white")
    glass_strip(g, -186.11, -180.13)
    for u in (180.10, 182.07, 184.15, 186.14):
        g.box(-u - .032, -u + .032, -.05, .045, Z - .02, HEAD + .01, "metal_white")
    for z in (HIGH, HEAD - .03):
        g.box(-186.17, -180.07, -.045, .04, z - .03, z + .03, "metal_white")
    g.box(-186.17, -180.07, -.06, .055, Z - .02, 3.73, "strip_grey")
    # west end: offices behind blinds, "Localiza" on frosted glass
    glazing(g, (85.65, 87.15), "glass_smoke", False)
    glazing(g, (83.62, 84.75), "glass_smoke", False)
    for q in ((72.45, 74.53, 76.52, 78.5), (79.3, 81.06, 82.96, 83.62)):
        glazing(g, q, strip=False)
        g.panel(-q[-1], -q[0], Z, HEAD, -.12, "blind_grey")
    one = {k: "ink_bronze" for k in ("logo_sl_white", "logo_sl_yellow")}
    for u0, u1, w in ((85.65, 87.15, 1.22), (83.62, 84.75, .80)):               # the mark of the car rental, in one tone
        g.art(c.logo("localiza_rent", one), w, -(u0 + u1) / 2, 5.13, .009)
    # blank wall with the name of the airport and the strip of logos
    letters(f, "Aeropuerto Internacional", -94.56, 6.61, .25, 3.85, "letter_grey", -.005)
    letters(f, "Palonegro", -94.56, 5.85, .58, 3.45, "letter_grey", -.005, .04)
    letters(f, "Bucaramanga", -94.56, 5.19, .35, 2.85, "letter_grey", -.005)
    name_plate(f, -94.58, 4.62)
    f.tube((-97.9, .025, 7.50), (-84.9, .025, 7.50), .028, "strip_grey", 6)
    # wall behind the canopy at the white box, west end of the offices, east end of the hall
    pc.wall(f, -98.1, -90.2, 8.40, 11.0, "clad_grey", thickness=.25)
    w = c.west(m, 70.9)
    pc.wall(w, VF, -112.0, 2.88, 8.45, "wall_white", thickness=.30)
    e = c.east(m, U1)
    pc.wall(e, -VR, -VF, F0, 8.45, "wall_white", thickness=.30, back=False)      # inside stands the wall of the hall, in the other half of the model
    # what stands in front of the glass: vending machine, double bins, plates of the airport
    c.ubox(m, 129.47, 130.50, -123.35, -122.54, Z - .02, 3.72, "gate_yellow")
    c.ubox(m, 129.47, 130.50, -123.35, -122.54, 3.72, 5.50, "white")
    v = c.land(m, -123.35)
    v.panel(-130.45, -129.80, 4.05, 5.40, .004, "glass_black")
    for i in range(5):
        for k in range(6):
            v.panel(-130.41 + .10 * k, -130.34 + .10 * k, 4.17 + .245 * i, 4.17 + .245 * i + .13 + .02 * ((i + k) % 3), .007, ("belt_red", "gate_yellow", "ramp_blue", "white", "shop_orange")[(i * 2 + k) % 5])
    v.panel(-130.45, -129.80, 3.80, 3.97, .004, "dark_grey")
    v.panel(-129.72, -129.55, 4.60, 4.98, .004, "dark_grey")
    v.panel(-129.70, -129.57, 5.05, 5.17, .004, "ramp_blue")
    e = c.east(m, 130.50)
    e.panel(122.62, 123.30, 3.80, 5.42, .004, "shop_violet")
    e.panel(122.62, 123.30, 3.80, 4.25, .007, "gate_yellow")
    for u in (143.70, 144.24):
        c.ubox(m, u, u + .48, -123.85, -123.38, Z, 4.43, "strip_grey", "dark_grey")
    g.box(-121.05, -119.89, .02, .04, 4.95, 5.41, "white")
    words(g, "aeropuertos", .155, -120.47, 5.27, "ink_orange", .043, resolution=1)
    words(g, "de Oriente", .155, -120.47, 5.10, "ink_blue", .043, resolution=1)
    g.box(-119.76, -119.44, .02, .04, 4.96, 5.40, "ramp_blue")
    words(g, "A", .36, -119.60, 5.18, "ink_white", .043, resolution=1)
    g.box(-120.48, -120.13, .02, .04, 4.44, 4.77, "ramp_blue")
    disc(g, -120.31, 4.575, .075, "ink_white", .043, 12)
    disc(g, -120.31, 4.575, .050, "ramp_blue", .046, 12)
    g.panel(-120.335, -120.295, 4.60, 4.72, .049, "ink_white")


def rounded(f, a0, a1, z0, z1, r, b, mat):
    """Flat plate with round corners."""
    q = [(x + r * math.cos(math.radians(t)), z + r * math.sin(math.radians(t))) for x, z, t0 in ((a1 - r, z1 - r, 0), (a0 + r, z1 - r, 90), (a0 + r, z0 + r, 180), (a1 - r, z0 + r, 270)) for t in range(t0, t0 + 91, 30)]
    f.face([(x, b, z) for x, z in q], mat)


def name_plate(f, a, z):
    """Steel plate 3.84 x .40 m under the name of the airport with the marks of Aeropuertos de Oriente, Supertransporte, Aerocivil and ANI; places and sizes from Street View (August 2023)."""
    f.box(a + .04, a + 3.80, -.01, .018, z + .01, z + .39, "strip_grey")
    rounded(f, a, a + 3.84, z, z + .40, .06, .020, "steel_plate")
    t = lambda body, x, y, cap, w, ink="ink_black", font=ROUND: letters(f, body, a + x, z + y, cap, w, ink, .021, .002, font, 1)
    plane = [(.18, .29), (.36, .325), (.24, .245), (.225, .20), (.215, .245)]                       # paper plane of the operator, drawn with thin lines, and its dotted trail
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 1)):
        (x0, y0), (x1, y1) = plane[i], plane[j]
        k = math.dist(plane[i], plane[j])
        n = (-(y1 - y0) / k * .0022, (x1 - x0) / k * .0022)
        f.face([(a + x0 - n[0], .0215, z + y0 - n[1]), (a + x1 - n[0], .0215, z + y1 - n[1]), (a + x1 + n[0], .0215, z + y1 + n[1]), (a + x0 + n[0], .0215, z + y0 + n[1])], "ink_grey")
    for i in range(9):
        g = math.radians(120 + 19 * i)
        x, y = .215 + .055 * math.cos(g), .195 + .055 * math.sin(g)
        f.panel(a + x - .006, a + x + .006, z + y - .0025, z + y + .0025, .0215, "ink_grey")
    t("Bucaramanga", .37, .285, .022, .14)
    t("aeropuertos", .29, .215, .052, .37)
    t("de oriente", .34, .150, .052, .31)
    f.art(c.logo("cannon"), .19, a + .80, z + .265, .022)
    f.art(c.logo("st"), .245, a + 1.175, z + .205, .022, step=.0012)
    t("VIGILADO", 1.38, .225, .040, .21, "ink_grey")
    t("SuperTransporte", 1.38, .165, .040, .43)
    f.art(c.logo("aero_a"), .17, a + 2.13, z + .205, .022)
    t("AERONÁUTICA CIVIL", 2.25, .225, .044, .49, font=None)
    t("UNIDAD ADMINISTRATIVA ESPECIAL", 2.25, .185, .020, .49, "ink_grey", None)
    f.art(c.logo("ani"), .235, a + 3.215, z + .205, .022)
    f.panel(a + 3.362, a + 3.366, z + .12, z + .30, .022, "ink_grey")
    t("Agencia Nacional de", 3.395, .235, .024, .29)
    t("Infraestructura", 3.395, .175, .042, .32)


# ---------------------------------------------------------------------------------- canopy
def lid(f, a, w, points, mat):
    """Upper face of a bar along a profile [(b, z), ...]."""
    for (b0, z0), (b1, z1) in zip(points, points[1:]):
        f.face([(a - w / 2, b1, z1), (a + w / 2, b1, z1), (a + w / 2, b0, z0), (a - w / 2, b0, z0)], mat)


def floodlight(f, a):
    """Small floodlight on an arm, its face turned outwards and down."""
    f.box(a - .03, a + .03, -.01, .16, 7.41, 7.46, "strip_grey")
    q = [(.12, 7.29), (.26, 7.51), (.20, 7.548), (.06, 7.328)]                    # section: lower and upper edge of the face, back
    p = lambda x, i: (a + x * .095, *q[i])
    lamp = lambda x, t: (a + x * .072, .1234 + .14 * t, 7.2879 + .22 * t)
    f.face([p(-1, 0), p(1, 0), p(1, 1), p(-1, 1)], "beige")
    f.face([lamp(-1, .15), lamp(1, .15), lamp(1, .85), lamp(-1, .85)], "lamp_flood")
    for i, j in ((1, 2), (2, 3), (3, 0)):
        f.face([p(-1, i), p(1, i), p(1, j), p(-1, j)], "beige")
    f.face([p(-1, 3), p(-1, 0), p(-1, 1), p(-1, 2)], "beige")
    f.face([p(1, 0), p(1, 3), p(1, 2), p(1, 1)], "beige")


def canopy(m):
    """Curved girders (thin web with two round holes over a flange), light ribs between them, panels of 0.53-0.63 m, purlins and a free pipe along the edge."""
    f = c.land(m, VF)
    PB, PZ = 6.07, 9.11                                                         # pipe
    cuts = [-.04] + [b for b, _ in SHEET[1:]]
    line = lambda b1, dz=.005: [(b, under(max(0, b)) + dz) for b in cuts if b <= b1 + 1e-6]
    pc.roof_sheet(f, -CE, -CW, [(b, z + .03) for b, z in line(9, 0)], .03, "canopy_sheet", "canopy_under", "joint_light", ribs=False)
    low = [(-.02, 7.58), (.37, 7.75), (.97, 8.00), (2.0, 8.38), (3.2, 8.70), (4.5, 8.84), (5.7, 8.97), (6.03, 9.02)]
    shape = low + [(6.03, 9.12), (5.46, 9.24)] + line(5.36)[::-1]
    for u in GIRDERS_W + GIRDERS_E:
        plate(f, -u, .05, shape, "girder_grey", [(.86, 8.25, .155), (2.07, 8.60, .14)], lambda p, q: p[1] > 8.24 and q[0] < p[0] and p[0] < 5.37, .010)
        rib(f, -u, .14, .03, [(b, z + .01) for b, z in low], "girder_grey")
        lid(f, -u, .14, [(4.5, 8.85), (5.7, 8.98), (6.03, 9.03)], "girder_grey")
        f.box(-u - .10, -u + .10, -.01, .02, 7.54, 8.20, "girder_grey")
        f.tube((-u - .04, PB, PZ), (-u + .04, PB, PZ), .105, "girder_grey", 14)
    ribs = line(5.36) + [(6.03, 9.17)]
    spans = list(zip([CW + .1] + GIRDERS_W + GIRDERS_E, GIRDERS_W + GIRDERS_E + [CE - .1]))
    for u0, u1 in spans:
        n = 2 if u1 - u0 < 2 else 6 if u1 - u0 < 4.5 else 10
        for i in range(1, n):
            a = -(u0 + (u1 - u0) * i / n)
            if i * 2 == n and u1 - u0 > 2:
                rib(f, a, .09, .10, ribs, "girder_grey")
                lid(f, a, .09, ribs[-2:], "girder_grey")
            else:
                rib(f, a, .03, .03, line(5.36), "joint_grey")
                f.box(a - .02, a + .02, 5.38, 5.44, 9.26, 9.365, "joint_grey")
    for b in (1.35, 2.75, 4.0):
        f.box(-CE + .01, -CW - .01, b - .028, b + .028, under(b) - .06, under(b) + .01, "girder_grey")
    f.box(-CE, -CW, 5.33, 5.39, 9.21, 9.29, "joint_light")
    f.box(-CE + .02, -CW - .02, -.01, .07, 8.115, 8.29, "joint_light")            # beam along the wall over the louvres
    f.tube((-CE, PB, PZ), (-CW, PB, PZ), .085, "girder_grey", 14)
    for a in (-CE + .035, -CW - .035):                                          # last ribs, from the pipe back to the wall
        rib(f, a, .07, .14, ribs, "girder_grey")
        lid(f, a, .07, ribs[-2:], "girder_grey")
    f.box(-CW - .06, -CW + .0, -.02, .5, 8.10, 8.42, "girder_grey")

    def bracket(u, k):                                                          # k = +1: on the west side of the girder
        a0, a1 = sorted((-u - .02 * k, -u + .33 * k))
        f.box(a0, a1, 2.66, 2.84, 8.78, 8.90, "joint_grey")
    foot = lambda u, k: (-u + .10 * k, .10, 8.17)
    tip = lambda u, k: (-u + .16 * k, 5.05, 9.10)
    mid = lambda u, k: (-u + .28 * k, 2.75, 8.80)
    tie = lambda p, q: f.tube(p, q, .008, "metal_dark", 4, caps=False)
    for k in (-1, 1):                                                           # cross over two bays, from a plate on the girder in the middle
        bracket(107.2, k)
    for u, k in ((104.05, 1), (110.37, -1)):
        tie(mid(107.2, k), foot(u, -k)), tie(mid(107.2, k), tip(u, -k))
        f.box(*sorted((-u - .02 * -k, -u + .22 * -k)), 4.96, 5.14, 9.05, 9.20, "joint_grey")
    for u, w in ((133.05, 129.3), (91.55, 87.75), (81.95, 78.8)):                 # single crosses: w lies to the west
        tie(tip(u, 1), foot(w, -1)), tie(foot(u, 1), tip(w, -1))
        for x, k in ((u, 1), (w, -1)):
            f.box(*sorted((-x - .02 * k, -x + .22 * k)), 4.96, 5.14, 9.05, 9.20, "joint_grey")
    for u, w in ((186.1, 180.0), (180.0, 173.6), (173.6, 167.24)):
        bracket(u, 1), tie(mid(u, 1), foot(w, -1))
    for u in (91.55, 110.37, 129.3):                                            # loudspeakers
        f.box(-u + .01, -u + .18, 2.42, 2.58, 8.60, 8.86, "metal_dark")
    lamps = GIRDERS_W[1:] + [(p + q) / 2 for p, q in zip([135.42] + GIRDERS_E, GIRDERS_E)] + GIRDERS_E
    for u in lamps:                                                             # one floodlight under each foot
        floodlight(f, -u)
    for u, b, z0, z1 in ((97.72, 2.6, 7.37, 8.64), (186.0, 2.55, 7.19, 8.62)):    # dome cameras on rods
        f.tube((-u, b, z0 + .17), (-u, b, z1), .02, "white", 6)
        f.box(-u - .10, -u + .03, b - .03, b + .03, z1 - .03, z1 + .02, "joint_grey") if u < 100 else f.box(-u - .12, -u + .03, b - .03, b + .03, z1 - .03, z1 + .02, "joint_grey")
        f.tube((-u, b, z0 + .09), (-u, b, z0 + .19), .12, "white", 12, .06)
        f.tube((-u, b, z0), (-u, b, z0 + .10), .05, "black", 12, .10)
    f.tube((-186.1, 6.27, 9.10), (-186.1, 6.27, 9.34), .14, "white", 14, .09)       # big one on the pipe
    f.tube((-186.1, 6.27, 8.97), (-186.1, 6.27, 9.11), .07, "black", 14, .13)


# ---------------------------------------------------------------------------------- roofs over the hall and between the hall and the departures hall
def vault(f, a0, a1, p, t, room):
    """Vault over the check-in hall. Its underside is left out over the room (a, b0, b1): the ceiling there hangs 3 cm lower and belongs to the other half of the model, and two halves are never settled
    against each other."""
    low, (a, b0, b1) = [(b, z - t) for b, z in p], room
    inner = [(b0, at(low, b0))] + [q for q in low if b0 < q[0] < b1] + [(b1, at(low, b1))]
    skin(f, a0, a1, p, "roof_white")
    skin(f, a0, a1, [q for q in low if q[0] < b0] + inner[:1], "panel_white", top=False)
    skin(f, a0, a1, inner[-1:] + [q for q in low if q[0] > b1], "panel_white", top=False)
    skin(f, a0, a, inner, "panel_white", top=False)
    for (x0, z0), (x1, z1) in zip(p, p[1:]):
        f.face([(a0, x0, z0 - t), (a0, x1, z1 - t), (a0, x1, z1), (a0, x0, z0)], "panel_white")
        f.face([(a1, x1, z1 - t), (a1, x0, z0 - t), (a1, x0, z0), (a1, x1, z1)], "panel_white")
    f.face([(a0, *low[-1]), (a1, *low[-1]), (a1, *p[-1]), (a0, *p[-1])], "panel_white")
    f.face([(a1, *low[0]), (a0, *low[0]), (a0, *p[0]), (a1, *p[0])], "panel_white")


def roofs(m):
    f = c.land(m, 0)
    top = sorted((-v, z) for v, z in VAULT)
    pc.roof_sheet(f, -87.9, -68.5, top, .30, "roof_white", "panel_white", "panel_white", ribs=False)
    vault(f, -CE, -98.1, top, .30, (-U1, 108.95, 122.60))
    for u0, u1 in ((68.5, 87.9), (98.1, CE)):
        pc.roof_ribs(f, -u1 + .05, -u0 - .05, top, "roof_white", 1.264)
    for u in AXES[:-1]:                                                         # translucent strips over the arches
        p = [(b, z + .06) for b, z in top[1:-1]]
        skin(f, -u - .75, -u + .75, p, "skylight_top")
        for a, k in ((-u - .75, 0), (-u + .75, 1)):
            for (b0, z0), (b1, z1) in zip(p, p[1:]):
                q = [(a, b0, z0 - .08), (a, b1, z1 - .08), (a, b1, z1), (a, b0, z0)]
                f.face(q[::-1] if k else q, "strip_grey")
        for (b, z), k in ((p[0], 0), (p[-1], 1)):
            q = [(-u - .75, b, z - .08), (-u + .75, b, z - .08), (-u + .75, b, z), (-u - .75, b, z)]
            f.face(q if k else q[::-1], "strip_grey")
    # gables: white infill under the vault, a grey louvre in the east one
    for u, frame, w0, w1 in ((U1, c.east, VR, VF), (70.9, c.west, VF, -112.0), (87.6, c.east, -112.0, VF), (98.1, c.west, VF, VR)):
        e = frame(m, u)
        s = -1 if frame is c.east else 1
        lo, hi = sorted((w0, w1))
        q = [(v, z - .14) for v, z in VAULT if lo < v < hi]
        q = [(lo, 8.0), (hi, 8.0), (hi, at(VAULT, hi) - .14)] + q[::-1] + [(lo, at(VAULT, lo) - .14)]
        pts = [(s * v, 0, z) for v, z in q]
        e.face(pts if s > 0 else pts[::-1], "panel_white")
    c.ubox(m, 70.93, 71.4, VF + .03, -122.3, 7.9, 8.41, "facade_white")
    e = c.east(m, U1)
    pc.louvre(e.at(0, .05), (111.6, 119.6, 8.42, 8.95), "strip_grey")
    # south edge of the vault, over the flat roofs
    a = c.apron(m, -107.55)
    pc.wall(a, 68.9, 187.3, 7.9, 8.35, "panel_white", thickness=.2)
    # flat roofs behind the hall
    deck = [(88.5, -108.7), (187.5, -108.7), (187.5, -93.76), (177.696, -103.888), (157.304, -84.192), (153.3, -80.5), (147.55, -80.5), (147.55, -97.0), (88.5, -97.0)]          # 15 cm into the wall of the square block
    c.uprism(m, deck, 7.6, 8.15, "panel_white", "deck_grey")
    for p, q in ((( 187.5, -108.7), (187.5, -93.98)), ((147.55, -80.5), (153.3, -80.5)), ((153.3, -80.5), (157.2, -84.3))):
        ts = pc.facade(m, c.F(*q), c.F(*p))                                     # parapets on the open sides
        ts.box(0, ts.length, -.18, .0, 7.6, 8.55, "panel_white")
    pc.wall(c.east(m, 187.5), 93.98, 112.6, F0, 8.5, "wall_white", thickness=.3)
    c.ubox(m, U1 - .2, 187.45, -112.6, -108.6, F0, 8.5, "wall_white", "deck_grey")
    s = c.apron(m, -80.5)
    pc.wall(s, DU - .1, 153.3, F0, 8.2, "wall_white", thickness=.3)
    d = pc.facade(m, c.F(157.35, -84.45), c.F(153.3, -80.5))
    pc.wall(d, 0, d.length, F0, 8.2, "wall_white", thickness=.3)
    # what lies on them
    c.ubox(m, 98.4, 157, -106.8, -105.4, 8.13, 8.42, "strip_grey")
    c.ubox(m, 98.4, 126.9, -105.3, -104.3, 8.13, 8.60, "roof_white")
    c.ubox(m, 126.9, 153.9, -108.5, -103.5, 8.13, 9.25, "panel_white", "roof_white")
    for u0, u1, v0, v1 in ((142.4, 152.0, -102.9, -101.1), (152.3, 155.7, -103.3, -94.4)):
        c.ubox(m, u0, u1, v0, v1, 8.13, 8.72, "panel_white", "deck_violet")
    for p, q in (((142.2, -100.9), (152.2, -100.9)), ((152.2, -100.9), (152.2, -94.2)), ((152.2, -94.2), (155.9, -94.2)), ((155.9, -94.2), (155.9, -103.3))):
        c.utube(m, (*p, 8.62), (*q, 8.62), .09, "white", 8)
        c.ubox(m, p[0] - .1, p[0] + .1, p[1] - .1, p[1] + .1, 8.13, 8.62, "strip_grey")
    # sloping dark glass over the lounge
    q = [(93.3, -103.9), (101, -103.9), (101, -98.9), (98.5, -97.6), (93.3, -97.6)]
    lo, hi = [(*c.F(*p), 8.13) for p in q], [(*c.F(u, v), 8.45 + (v + 103.9) * .30) for u, v in q]
    m.hexa(lo[::-1], hi[::-1], "metal_white", "glass_black")
    for u in (94.8, 96.4, 98.0, 99.6):
        c.bar(m, (*c.F(u, -103.85), 8.49), (*c.F(u, -98.2), 8.49 + 5.65 * .30), .07, .07, "metal_white")
    # ducts between the offices and the hall, behind the street wall
    c.uprism(m, [(87.85, -122.95), (98.2, -122.95), (98.2, -108.6), (87.85, -108.6)], 7.9, 8.25, "panel_white", "deck_grey")
    for u in (89.3, 90.7, 92.1):
        pc.duct(c.apron(m, 0), [(u, -116.0, 9.0), (u, -99.2, 9.0)], .33, "duct_silver", 8.2)
    # white box over the letters: lift or water tank, with the duct that leaves it to the west
    c.ubox(m, 93.95, 98.0, -123.12, -119.6, 8.2, 13.90, "clad_ivory")
    c.ubox(m, 93.90, 98.05, -123.17, -119.55, 13.90, 14.04, "joint_light")
    w = c.west(m, 93.95)
    for v0, v1 in ((-122.75, -122.45), (-122.05, -121.75)):
        w.box(v0, v1, -.02, .03, 11.1, 12.6, "dark_grey")
        for i in range(9):
            w.box(v0 + .02, v1 - .02, .02, .05, 11.16 + .16 * i, 11.22 + .16 * i, "strip_grey")
    pc.duct(c.apron(m, 0), [(94.0, -120.9, 12.9), (92.3, -120.9, 12.9), (92.3, -120.9, 8.7)], .38, "duct_silver")
    for v in (-122.1, -119.8):                                                  # frame with mesh around the machines
        for u in (88.6, 90.2, 91.6):
            c.utube(m, (u, v, 8.2), (u, v, 12.4), .04, "strip_grey", 6)
        for z in (10.2, 11.3, 12.4):
            c.utube(m, (88.6, v, z), (91.6, v, z), .035, "strip_grey", 6)
        c.land(m, v).sheet([(-91.6, 0, 8.3), (-88.6, 0, 8.3), (-88.6, 0, 12.38), (-91.6, 0, 12.38)], "chainlink")
    r = c.apron(m, 0)
    pc.ac_unit(r, 88.7, -121.6, 8.25, 2.6, 1.4, 1.9)
    for a, b in ((103.5, -102.6), (107.2, -102.4), (112.0, -101.0), (117.6, -102.7), (122.4, -100.6), (159.0, -99.0), (162.4, -96.4), (159.6, -91.8), (170.6, -107.6)):
        pc.ac_unit(r, a, b, 8.15, 1.9, 1.1, 1.25)
    for q in ([(105.4, -102.0, 8.75), (105.4, -99.2, 8.75), (116.0, -99.2, 8.75)], [(124.3, -100.0, 8.75), (133.0, -100.0, 8.75), (133.0, -103.6, 8.75)],
              [(160.9, -98.4, 8.7), (166.0, -98.4, 8.7), (166.0, -104.0, 8.7)]):
        pc.duct(r, q, .22, "duct_silver", 8.15)


def mast(m, u, v, z0, z1, side, bands, r=.035, bay=1.0):
    """Triangular lattice mast; bands = materials from the foot to the top."""
    t, s = c.F(u, v)
    R = side / math.sqrt(3)
    leg = [(t + R * math.cos(math.radians(a)), s + R * math.sin(math.radians(a))) for a in (90, 210, 330)]
    n, nb = max(1, round((z1 - z0) / bay)), len(bands)
    mat = lambda z: bands[min(nb - 1, int((z - z0) / (z1 - z0) * nb))]
    for k in range(nb):
        a, b = z0 + (z1 - z0) * k / nb, z0 + (z1 - z0) * (k + 1) / nb
        for p in leg:
            m.tube((*p, a - .02), (*p, b), r, bands[k], 5, caps=k == nb - 1)
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        for k in range(3):
            p, q = leg[k], leg[(k + 1) % 3]
            p, q = (p, q) if (i + k) % 2 else (q, p)
            m.tube((*p, a), (*q, b), r * .45, mat((a + b) / 2), 4, caps=False)
            m.tube((*p, b), (*q, b), r * .40, mat((a + b) / 2), 4, caps=False)
    return leg


def masts(m):
    c.ubox(m, 167.1, 168.9, -99.5, -97.7, 7.9, 8.40, "concrete")
    leg = mast(m, 168.0, -98.6, 8.38, 33.2, 1.25, ["mast_red", "mast_white"] * 3 + ["mast_red"], .042, .95)
    t, s = c.F(168.0, -98.6)
    for z, k in ((20.0, .90), (31.0, 1.0)):                                     # collars with small aerials
        for i in range(4):
            a, b = math.radians(90 * i + 20), math.radians(90 * i + 110)
            p, q = [(t + k * math.cos(x), s + k * math.sin(x), z) for x in (a, b)]
            m.tube(p, q, .025, "strip_grey", 5)
            m.tube((*p[:2], z - .5), (*p[:2], z + .9), .03, "mast_white", 6)
            m.tube(p, (t + .3 * math.cos(a), s + .3 * math.sin(a), z), .02, "strip_grey", 5)
    d = c.land(m, -98.6).at(-168.0, .70, 16.0)
    d.tube((0, 0, 0), (0, .10, 0), .42, "mast_white", 18, .46)
    d.tube((0, -.55, 0), (0, .02, 0), .04, "strip_grey", 6)
    y = leg[1][1]                                                               # head: cross bar between two legs with three rods and the red lamp
    m.tube((leg[1][0], y, 33.12), (leg[2][0], y, 33.12), .03, "strip_grey", 6)
    for x, h in ((-.40, 34.3), (.12, 34.0), (.42, 34.2)):
        m.tube((t + x, y, 33.0), (t + x, y, h), .018, "mast_white", 5)
    m.tube((t - .14, y, 33.12), (t - .14, y, 33.36), .07, "lamp_red", 8)
    c.ubox(m, 151.05, 151.55, -102.3, -101.8, 8.5, 8.80, "concrete")
    leg = mast(m, 151.3, -102.05, 8.78, 21.6, .30, ["mast_white"] * 3, .022, .6)
    c.utube(m, (151.3, -102.05, 20.8), (151.3, -102.05, 22.2), .015, "strip_grey", 5)
    o = c.F(151.3, -102.05)
    for z in (20.95, 21.45):
        for p in leg:
            m.tube((*p, z), (*o, z), .012, "strip_grey", 4)
        c.utube(m, (151.3, -102.05, z), (151.3, -101.0, z), .014, "strip_grey", 5)
        for i in range(4):
            c.utube(m, (151.3 - .22 + .02 * i, -101.06 - .22 * i, z), (151.3 + .22 - .02 * i, -101.06 - .22 * i, z), .009, "strip_grey", 4)


# ---------------------------------------------------------------------------------- west block and shell of the departures hall
def sloped(f, a0, a1, z0, roof, mat, sign=1):
    """Closes a wall between the level z0 and a sloping roof: roof(v) at a = sign * v."""
    n = max(1, round((a1 - a0) / 4))
    for i in range(n):
        x, y = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        f.face([(x, 0, z0), (y, 0, z0), (y, 0, roof(sign * y)), (x, 0, roof(sign * x))], mat)


def banded(f, a0, a1, profile, t=.25):
    """Sheet roof of the west block, cut into the clean and the dirty bands of the satellite picture."""
    p = sorted(profile)
    low = [(b, z - t) for b, z in p]
    cuts = [a0, *sorted(x for q in BANDS for x in q if a0 + .01 < x < a1 - .01), a1]
    for x, y in zip(cuts, cuts[1:]):
        mat = "roof_dusty" if any(q0 < (x + y) / 2 < q1 for q0, q1 in BANDS) else "roof_sheet"
        skin(f, x, y, p, mat)
        if y - x > .5 and p[-1][0] - p[0][0] > 6:
            pc.roof_ribs(f, x, y, p, mat, 1.0)
    skin(f, a0, a1, low, "panel_white", top=False)
    for (b0, z0), (b1, z1) in zip(p, p[1:]):
        f.face([(a0, b0, z0 - t), (a0, b1, z1 - t), (a0, b1, z1), (a0, b0, z0)], "panel_white")
        f.face([(a1, b1, z1 - t), (a1, b0, z0 - t), (a1, b0, z0), (a1, b1, z1)], "panel_white")
    f.face([(a0, *low[-1]), (a1, *low[-1]), (a1, *p[-1]), (a0, *p[-1])], "panel_white")
    f.face([(a1, *low[0]), (a0, *low[0]), (a0, *p[0]), (a1, *p[0])], "panel_white")


def west_block(m):
    """Offices on two floors over an open lower level. White, with one sheet roof that rises towards the road and ends in a curved ribbed eave."""
    ap = c.apron(m, 0)
    E = 90.2                                                                    # east end of the upper storey
    roof = lambda v: at(WEST_ROOF, v) - .2
    banded(ap, WU - .1, 88.6, WEST_ROOF[2:])
    banded(ap, WU - .1, 91.0, WEST_ROOF[:3])
    banded(ap, 88.55, 91.0, [(-102.0, 14.4), (-97.9, at(WEST_ROOF, -97.9))])
    pc.wall(c.apron(m, -98.0), 88.5, 90.2, 11.4, at(WEST_ROOF, -98.0) - .1, "wall_white", thickness=.2)
    # curved eave
    f = c.land(m, -110.3)
    eave = [(-.02, 12.50), (.35, 12.62), (.75, 12.90), (1.12, 13.34), (1.42, 13.86), (1.62, 14.32), (1.70, 14.55)]
    for (b0, z0), (b1, z1) in zip(eave, eave[1:]):
        x0, x1 = 90.2 + (z0 - 12.5) * .42, 90.2 + (z1 - 12.5) * .42
        f.face([(-x0, b0, z0), (-WU + .1, b0, z0), (-WU + .1, b1, z1), (-x1, b1, z1)], "soffit_green")
        f.face([(-x0, b0, z0), (-x1, b1, z1), (-x1, -.02, z1), (-x0, -.02, z0)], "panel_white")
        f.face([(-WU + .1, b1, z1), (-WU + .1, b0, z0), (-WU + .1, -.02, z0), (-WU + .1, -.02, z1)], "panel_white")
    n = 66
    for i in range(1, n):
        rib(f, -WU - (E - WU) * i / n, .05, .035, eave, "soffit_green")
    # street side of the upper storey: white band, dark strip with white posts under the eave
    pc.wall(f, -E, -WU, 2.9, 12.0, "wall_white", thickness=.25)
    f.panel(-E, -WU, 12.0, 12.52, -.08, "lamp_ribbon")
    for i in range(23):
        a = -E + .05 + (E - WU - .1) * i / 22
        f.box(a - .06, a + .06, -.10, .0, 11.98, 12.54, "wall_white")
    e = c.east(m, E)
    pc.wall(e, 98.0, 110.3, 8.0, 12.52, "wall_white", thickness=.25)
    sloped(e, 98.0, 110.3, 12.52, lambda v: roof(-v), "wall_white", 1)
    e = c.east(m, 88.5)                                                         # step between both roofs
    sloped(e, -WS + .05, 98.0, 11.4, lambda v: roof(-v), "panel_white", 1)
    # projecting storey over the slope: two groups of windows with blinds, screen of slats on its ledge
    p, X = c.land(m, -112.2), 57.2
    wins = [((65.67, 69.1), (67.41,)), ((58.37, 64.54), (60.48, 62.53))]
    pc.wall(p, -70.9, -X, 2.92, 9.11, "wall_white", [(*iv(*w), 4.53, 6.68) for w, _ in wins], thickness=.25)
    for w, posts in wins:
        a0, a1 = iv(*w)
        p.panel(a0, a1, 4.53, 6.68, -.09, "blind_glass")
        for a in (a0 + .015, a1 - .015):
            p.box(a - .015, a + .015, -.10, -.075, 4.53, 6.68, "metal_dark")
        for u in posts:
            p.box(-u - .04, -u + .04, -.10, -.05, 4.53, 6.68, "frame_light")
        for z in (4.545, 6.665):
            p.box(a0, a1, -.10, -.075, z - .015, z + .015, "metal_dark")
    p.panel(-67.37, -65.69, 4.54, 5.34, -.075, "glass_black")                     # grille in the lower part of one pane: five flat slats (Street View, August 2023)
    for i in range(5):
        p.box(-67.36, -65.70, -.07, -.045, 4.575 + .152 * i, 4.70 + .152 * i, "slat_grey")
    pc.wall(c.west(m, X), -112.2, -110.25, 2.92, 9.11, "wall_white", thickness=.2)
    down(ap, X, 70.9, -112.2, -108.7, 2.92, "soffit")
    up(ap, X, 70.9, -112.2, -110.3, 9.11, "deck_grey")
    s, side = c.land(m, -111.9), c.west(m, 57.57)
    for i in range(16):
        z = 9.24 + .14 * i
        s.box(-70.0, -57.57, -.05, 0, z, z + .082, "slat_grey")
        side.box(-111.9, -110.35, -.05, 0, z, z + .082, "slat_grey")
    for k in range(7):
        a = -57.67 - 12.23 * k / 6
        s.box(a - .04, a + .04, -.14, -.05, 9.08, 11.42, "strip_grey")
    side.box(-110.55, -110.45, -.14, -.05, 9.08, 11.42, "strip_grey")
    for u in (60.0, 64.0):
        pc.ac_unit(ap, u, -111.2, 9.1, 1.8, .85, 1.5)
    # recessed lower storey behind the slope: strip windows under the soffit, dark base
    q = c.land(m, -108.7)
    strips = [(*iv(58.7 + 3.1 * i, 61.0 + 3.1 * i), 1.92, 2.49) for i in range(4)][::-1]                     # Street View, August 2023
    pc.wall(q, -72.05, -56.6, F0, 2.97, "wall_white", strips, thickness=.25)
    for w in strips:
        pc.window(q, w, 2, (), "glass_black", "metal_dark", depth=.07, bar=.035, sill=None)
    q.box(-72.0, -56.6, -.01, .02, F0, 1.40, "base_dark")
    c.ubox(m, 59.2, 70.0, -112.13, -111.99, 2.68, 2.93, "beam_maroon")            # thin beam under the front edge of the soffit
    c.ubox(m, 57.3, 57.93, -112.19, -108.65, F0, 2.97, "wall_white")                # pier under the corner
    for k, x0, x1 in ((c.west(m, 57.3), -112.21, -108.7), (c.east(m, 57.93), 108.7, 112.21), (c.land(m, -112.19), -57.95, -57.28)):
        k.box(x0, x1, -.01, .02, F0, 1.40, "base_dark")
    c.ubox(m, 56.37, 57.32, -112.2, -111.98, F0, 3.45, "wall_white")                # low wall where the gate ends
    # west wall: blank with one slit window. At its southern corner the pavement beside the service road goes in under the building (photo from the tower)
    w = c.west(m, WU)
    # its lower level, seen on V2 (22 Dec 2026, 290.4-292.2 s, three frames with solved cameras): a lit doorway and two steel doors side by side towards the yard
    low_wall(w, -110.3, VL, 3.25, [(-93.70, -91.90, 2.45), (-88.00, -85.06, 3.00), (-84.96, -82.02, 3.00)], .25)
    c.room(w, -93.72, -91.88, 0, 2.47, 3.0, -.25)
    for a, b in ((-88.00, -85.06), (-84.96, -82.02)):
        pc.door(w, a, b, 3.00, 2, "door_steel")
        w.panel(a, b, F0, 3.00, -.24, "void")
    pc.wall_light(w, -92.80, 2.80)
    pc.wall(w, -110.3, WS, 3.25, 11.95, "wall_white", [(-86.4, -79.6, 5.90, 6.25)], thickness=.25)
    w.panel(-86.4, -79.6, 5.90, 6.25, -.10, "lamp_ribbon")
    for v in (-86.37, -84.1, -81.5, -79.63):
        w.box(v - .03, v + .03, -.13, -.06, 5.90, 6.25, "metal_white")
    sloped(w, -110.3, WS, 11.95, roof, "wall_white")
    w.box(-77.96, -77.94, -.01, .004, 3.3, 11.95, "strip_grey")
    south_side(m)
    # lower level: open to the service road, with columns behind its kerb and a plain wall behind them, olive-grey below and white above, lit by one lamp in every bay.
    # Read on V2 (305-310 s, six frames with solved cameras) between bridges 2 and 3 and beside bridge 3; what the white blocks hide is supposed to go on the same way
    down(ap, WU + .25, DU, VL, WS, 3.25, "soffit_low")
    low = c.apron(m, VL)
    low_wall(low, WU + .25, DU, 3.25, thickness=.2, base="dado_low", over="wall_low")            # V3 by day: nearly black, the sun never gets there
    for u in (77.9, 85.0, 121.0):                                               # grilles under the ceiling
        low.box(u - .56, u + .56, -.01, .03, 2.18, 2.64, "louvre_grey")
        for k in range(5):
            low.box(u - .50, u + .50, .025, .05, 2.22 + .08 * k, 2.26 + .08 * k, "strip_grey")
    for u in (112.0, 113.1):                                                    # two small boxes with their conduits
        low.box(u - .12, u + .12, -.01, .09, 2.02, 2.28, "dark_grey")
        low.tube((u, .03, 2.26), (u, .03, 3.27), .016, "light_grey", 5)
    for i in range(14):
        u = 57.6 + 6.43 * i
        pc.column(m, *c.F(u, -77.95), 3.3, .45, "column_low", 18)
        pc.strip_light(ap, u + 3.2, -78.9, 3.25, 1.3)
    w.tube((-76.65, -.02, 3.75), (-76.65, .45, 3.95), .025, "dark_grey", 6)        # small lamp of the corner
    w.box(-76.78, -76.52, .40, .62, 3.90, 3.97, "dark_grey")
    w.face([(-76.76, .42, 3.895), (-76.54, .42, 3.895), (-76.54, .60, 3.895), (-76.76, .60, 3.895)], "lamp_warm")
    # departures hall: roof, eave over its north wall, east end
    pc.roof_sheet(ap, 88.4, DU + .1, DEP_ROOF, .25, "roof_sheet", "soffit_green", "panel_white", ribs=False)
    pc.roof_ribs(ap, 88.6, DU, DEP_ROOF, "roof_sheet", 1.0)
    d = lambda v: at(DEP_ROOF, v) - .2
    north = c.land(m, -97.0)
    small = [(*iv(127.6 + 3.7 * i, 128.9 + 3.7 * i), 10.5, 11.2) for i in range(5)][::-1]
    band = [(*iv(101.5, 123.0), 10.5, 11.7)]
    pc.wall(north, -DU, -88.4, 7.6, d(-97.0), "wall_white", small + band, thickness=.25)
    for w0 in small:
        pc.window(north, w0, 1, (), "lamp_ribbon", "metal_dark", sill=None)
    pc.window(north, band[0], 14, (), "glass_blue", "metal_white", sill=None)
    north.panel(band[0][0], band[0][1], 10.5, 11.7, -.24, "interior_wall")
    e = c.east(m, DU)
    low_wall(e, -VL, 97.0, 3.25, thickness=.25)
    pc.wall(e, -WS, 97.0, 3.25, 11.7, "wall_white", thickness=.25, back=False)    # inside stands the wall of the waiting hall
    sloped(e, -WS, 97.0, 11.7, lambda v: d(-v), "wall_white", 1)


def south_side(m):
    """Apron side of the west block and of the departures hall: white wall, strip of glass, rounded eave. What was a silver duct here until 1.5.0 is that eave."""
    f = c.apron(m, WS)
    x0, x1, end = PANES[0], PANES[-1], 148.7
    strips = [(x0, 63.8, ROWS[0], 10.65), (63.8, OFFICES, ROWS[0], 10.65), (OFFICES, x1, SILL, 10.65)]
    doors = [(a, b, 3.25, hi) for a, b, _, hi in ((64.45, 66.85, Z, 6.20), *SOUTH_DOORS)]              # without a sill: under the floor the slab of the pier touches this plane
    pc.wall(f, WU, DU, 3.25, 10.72, "wall_white", doors + strips, thickness=.14, back=False)
    g, b = f.at(0, -.10), .055
    for i, (p, q) in enumerate(zip(PANES, PANES[1:])):
        lo = ROWS[0] if q <= OFFICES + .01 else SILL
        if p < 67:                                                              # rooms that are lit at dusk (V2)
            kind = "lamp_ribbon"
        elif q <= OFFICES + .01:
            kind = ("glass_slate", "glass_haze")[(i * 5) % 7 % 2]
        elif (p, q) == WHITE_PANE:
            g.panel(p, q, lo, 10.65, .03, "panel_white")
            continue
        elif p == OFFICES:                                                      # pale door with a dark lower pane
            g.panel(p, q, lo, 10.65, .02, "blind_pane")
            g.panel(p + .16, q - .16, ROWS[1] - .15, 9.2, .024, "glass_slate")
            continue
        else:
            kind = "glass_grey" if p == 99.6 else "glass_dark"
        g.panel(p, q, lo, ROWS[2], 0, kind)
        g.panel(p, q, ROWS[2], 10.65, 0, "glass_slate" if kind.startswith("glass_") and kind != "glass_haze" else kind)
        fall = {70.5: .62, 76.7: .30, 80.0: .55, 83.5: .42}.get(p)              # roller blinds let down behind some panes (V2)
        if fall:
            g.panel(p + .05, q - .05, 10.65 - fall * (10.65 - lo), 10.65, .006, "blind_pane")
    for u in PANES:
        f.box(u - .035, u + .035, -.12, -.02, (ROWS[0] if u <= OFFICES else SILL), 10.66, "frame_light")
    for z in ROWS:
        f.box(x0 if z > ROWS[0] else OFFICES, x1, -.115, -.045, z - .03, z + .03, "frame_light")
    f.box(141.45, 142.30, -.11, -.05, SILL, 9.69, "glass_black")                  # pane that stands open over a dark lower half
    # eave with its gutter; its ends stand past the wall
    a0 = 56.95
    skin(f, a0, end, EAVE[:5], "eave_grey", top=False)
    skin(f, a0, end, [(EAVE[5][0], EAVE[5][1]), (EAVE[4][0], EAVE[4][1])], "eave_grey")
    skin(f, a0, end, [EAVE[6], EAVE[5]], "eave_grey")
    skin(f, a0, end, [(1.02, 11.93), EAVE[6]], "eave_grey")
    f.face([(a0, 1.02, 11.80), (a0, 1.02, 11.93), (end, 1.02, 11.93), (end, 1.02, 11.80)], "strip_grey")
    up(f, a0, end, -.02, 1.02, 11.80, "gutter_grey")
    for x, k in ((a0, 0), (end, 1)):
        q = [(x, b, z) for b, z in [(-.02, 10.65)] + EAVE[1:] + [(-.02, 11.93)]]
        f.face(q if k else q[::-1], "eave_grey")
    f.face([(DU - .02, -.02, 10.65), (DU - .02, -.02, 11.93), (end, -.02, 11.93), (end, -.02, 10.65)], "eave_grey")
    f.panel(WU, a0 + .02, 10.72, 11.78, 0, "wall_white")                         # corner beside the west end of the eave, up to the roof: open until the check of the first export of 1.6.0
    # white fin that closes the strip at its west end, cut to the curve of the eave
    f.extrude([(-.02, 7.9), (1.16, 7.9), (1.16, 11.17), (.88, 10.89), (.45, 10.69), (-.02, 10.64)], 57.1, 57.7, "wall_white")


# ---------------------------------------------------------------------------------- interior of the check-in hall
def shelves(f, a0, a1, z0, z1, b, rows, seed, mats, depth=.30):
    """Shop shelving against a wall with coloured goods."""
    f.box(a0, a1, b, b + .04, z0, z1, "white")
    k = seed
    for r in range(rows):
        z = z0 + (z1 - z0) * r / rows
        f.box(a0, a1, b, b + depth, z, z + .03, "white")
        n = max(2, int((a1 - a0) / .42))
        for i in range(n):
            k = (k * 1103515245 + 12345) % 2147483648
            w, h = (a1 - a0) / n, (z1 - z0) / rows
            x = a0 + w * i
            f.box(x + .04, x + w - .05, b + .04, b + depth - .06, z + .03, z + h * (.45 + .4 * ((k >> 8) % 100) / 100), mats[(k >> 16) % len(mats)])


def sign(k):
    """Plate material of desk k and what it shows, from the video V4 (about 2024, 64 to 127 s). Desks 37 to 42 were of Spirit, which no longer flies here (December 2026): they carry the plate of the free desks."""
    if k <= 6:
        return ("plate_latam", "latam") if k < 6 else ("plate_premium", "latam")
    if k in (11, 12):
        return "white", "clic"
    if k == 16:
        return "plate_satena", "satena"
    if 17 <= k <= 22:
        return "white", "copa"
    if 23 <= k <= 26:
        return "plate_wingo", "wingo"
    if 27 <= k <= 34:
        return ("plate_avianca" if k <= 32 else "black"), "avianca"
    return "white", None


def operator(f, a, z, w, b):
    """Mark of the operator of the airport: a = left end, z = foot of its second line, w = width."""
    letters(f, "aero", a, z + .20 * w, .15 * w, .35 * w, "ink_orange", b, .002, ROUND, 1)
    letters(f, "puertos", a + .365 * w, z + .20 * w, .15 * w, .60 * w, "ink_grey", b, .002, ROUND, 1)
    letters(f, "de", a + .24 * w, z, .15 * w, .16 * w, "ink_grey", b, .002, ROUND, 1)
    letters(f, "oriente", a + .425 * w, z, .15 * w, .54 * w, "ink_orange", b, .002, ROUND, 1)
    letters(f, "OPERADO POR KAC", a + .36 * w, z - .115 * w, .065 * w, .61 * w, "ink_grey", b, .002, None, 1)


def desk_plate(f, a, z, k):
    """Plate .99 x .64 m in an aluminium frame over desk k, its number above the right end."""
    w, h, b = .493, .32, .034
    mat, name = sign(k)
    f.box(a - w, a + w, -.01, .030, z - h, z + h, "aluminium")
    f.panel(a - w + .014, a + w - .014, z - h + .014, z + h - .014, b, mat)
    e = b + .003
    small = lambda body, size, dz, ink="ink_white": words(f, body, size, a, z + dz, ink, e, resolution=1)
    if name == "latam":
        f.art(c.logo("latam", {"logo_latam_blue": "ink_white", "logo_latam_red": "ink_white"}), .66, a, z + (.07 if k == 6 else 0), e)
        if k == 6:
            small("Premium Access", .10, -.10)
    elif name == "clic":
        f.art(c.logo("clic"), .56, a, z, e)
    elif name == "satena":
        f.art(c.logo("satena", {"logo_satena_blue": "ink_white"}), .70, a, z + .02, e)
    elif name == "copa":
        f.art(c.logo("copa"), .74, a, z + .06, e)
        f.panel(a - w + .014, a + w - .014, z - h + .014, z - h + .090, e, "black")
        words(f, "A STAR ALLIANCE MEMBER", .055, a, z - h + .050, "ink_white", e + .003, resolution=1)
    elif name == "wingo":
        f.art(c.logo("wingo"), .50, a, z + .08, e)
        small("Fila General", .095, -.09)
        small("Check-in", .080, -.19, "ink_yellow")
    elif name == "avianca":
        f.art(c.logo("avianca"), .64, a, z + .09, e)
        small("Registro" if k <= 32 else "Clase Ejecutiva", .100, -.08)
        small("Check-in" if k <= 32 else "Business Class", .080, -.19)
    else:
        operator(f, a - .37, z - .03, .36, e)
        for x, ink in ((.10, "shop_blue"), (.30, "ramp_blue")):
            disc(f, a + x, z + .01, .068, ink, e, 16)
        f.face([(a + .062, e + .002, z - .005), (a + .138, e + .002, z - .005), (a + .115, e + .002, z + .030), (a + .085, e + .002, z + .030)], "ink_white")
        f.face([(a + .30 + .060 * math.cos(math.pi * i / 8), e + .002, z + .012 + .050 * math.sin(math.pi * i / 8)) for i in range(9)], "ink_white")
    letters(f, str(k), a + w - (.13 if k < 10 else .25), z + h + .05, .165, .11 if k < 10 else .23, "ink_orange", .002, .003, SLAB, 2, .02)


def desk_pair(f, a0, a1):
    """Block of two desks that looks at +b: white front with a dark plinth, a step back at .87 m, dark edges, cream sides with a dark pad."""
    f.box(a0 + .04, a1 - .04, -.78, -.03, 0, .10, "dark_grey")
    f.box(a0, a1, -.82, 0, .10, .865, "white")
    f.box(a0 - .008, a1 + .008, -.82, .012, .865, .88, "dark_grey")
    f.box(a0 + .06, a1 - .06, -.62, -.20, .88, 1.065, "white")
    f.box(a0 + .05, a1 - .05, -.63, -.19, 1.065, 1.08, "dark_grey")
    for x, y in ((a0 - .006, a0), (a1, a1 + .006)):
        f.box(x, y, -.80, -.03, .12, .85, "beige")
    f.box(a1 + .006, a1 + .022, -.52, -.26, .30, .74, "ramp_dark")
    for q in (.24, .74):
        x = a0 + (a1 - a0) * q
        f.box(x - .19, x + .19, -.74, -.71, .96, 1.16, "black")
        f.box(x - .03, x + .03, -.735, -.715, .86, .98, "black")
        f.tube((x + .32, -.40, 1.08), (x + .32, -.40, 1.13), .045, "black", 8, .02)


def scale(f, a0, a1):
    """Scale and belt between two blocks."""
    f.box(a0, a1, -.80, -.05, 0, .30, "dark_grey")
    f.box(a0 + .03, a1 - .03, -.78, -.07, .30, .33, "steel")
    f.box(a0, a1, -2.10, -.83, 0, .46, "steel")
    f.box(a0 + .04, a1 - .04, -2.08, -.85, .46, .48, "rubber")


def belts(f, points):
    """Queue barriers of the video: black posts on square feet and a red belt. None interrupts the belt."""
    last = None
    for p in points:
        if p:
            f.box(p[0] - .17, p[0] + .17, p[1] - .17, p[1] + .17, 0, .03, "black")
            f.tube((*p, .03), (*p, 1.0), .035, "black", 6)
            if last:
                f.sheet([(*last, .86), (*p, .86), (*p, .93), (*last, .93)], "belt_red")
        last = p


def fit(f, body, size, a, z, ink, most):
    """Line of a standing board, centred on `a` and never wider than `most`; `size` is the height of the type."""
    wide = min(most, .52 * size * len(body))
    letters(f, body, a - wide / 2, z - size * .35, size * .70, wide, ink, .004, .001, ROUND, 2 if size > .12 else 1)


def totem(m, u, v, mat, name, inks, wide, high, lines=()):
    """Standing board across the hall, printed on both sides: the mark above, lines (text, size, z, ink) below."""
    for k, a in ((c.west(m, u, Z), v), (c.east(m, u + .10, Z), -v)):
        k.box(a - wide / 2, a + wide / 2, -.05, 0, .06, high, mat)
        k.art(c.logo(name, inks), wide * .74, a, high - .30, .004)
        for body, size, z, ink in lines:
            fit(k, body, size, a, z, ink, wide * .84)
    c.ubox(m, u - .22, u + .32, v - wide / 2 - .08, v + wide / 2 + .08, Z - .01, Z + .05, "dark_grey")


def kiosk(f, a, b):
    """Self check-in machine of Avianca that looks at +b: red body, white tray, leaning screen between two tall red fins."""
    k = f.at(a, b)
    k.box(-.36, .36, -.42, .22, 0, .08, "black")
    k.box(-.27, .27, -.36, .10, .08, .92, "plate_avianca")
    k.box(-.36, .36, -.30, .24, .92, .98, "white")
    k.box(-.14, .14, -.02, .16, .98, 1.02, "black")
    for x in (-.31, .27):
        k.extrude([(-.36, .95), (-.12, .95), (-.24, 1.86), (-.34, 1.86)], x, x + .04, "plate_avianca")
    q = lambda x, z, d: (x, -.13 - .11 * (z - .95) / .91 + d, z)
    k.face([q(-.27, 1.12, .02), q(.27, 1.12, .02), q(.27, 1.56, .02), q(-.27, 1.56, .02)], "white")
    k.face([q(-.24, 1.15, .024), q(.24, 1.15, .024), q(.24, 1.53, .024), q(-.24, 1.53, .024)], "lamp_screen")
    k.face([q(-.27, 1.56, .02), q(.27, 1.56, .02), q(.27, 1.56, -.05), q(-.27, 1.56, -.05)], "white")
    k.face([q(.27, 1.12, -.05), q(-.27, 1.12, -.05), q(-.27, 1.56, -.05), q(.27, 1.56, -.05)], "white")


def check_in(m):
    """Desks 1 to 42 from east to west in 21 pairs, the wall behind them and what stands before them, after the video V4. Six of its frames (68.2 to 128.5 s) were solved together against the glazing of the front,
    whose measures are known, and the arches (6.32 m apart): wall v -110.6, front of the desks v -114.5, pairs every 2.64 m, plates .99 x .64 m at z 5.9; +-.15 m across the hall, +-.3 m along it."""
    wall, d = c.land(m, -REAR), c.land(m, -FRONT, Z)
    top = at(VAULT, -REAR) - .32
    x0, x1 = -186.32, -98.3
    # one plane from the floor to the vault: smooth below, panels of 1.264 m above the fascia, in the three middle ones of every bay the grille
    pc.wall(wall, -EAST_WALL, x1, 3.45, top, "hall_wall", thickness=.2)
    pc.wall(wall, x0, -EAST_WALL, 6.95, top, "hall_wall", thickness=.2)
    down(wall, x0, -171.6, -1.55, -.01, 6.95, "ceiling")                         # soffit over the shops of the east end
    x = AXES[0] - 1.264 * 4
    while x < 186.2:
        wall.panel(-x - .006, -x + .006, 6.47 if x < 157.6 else 6.98, top - .02, .003, "dark_grey")
        x += 1.264
    for z in (7.34, 7.90):
        wall.panel(x0, x1, z - .006, z + .006, .003, "dark_grey")
    for u in AXES:
        for i in (1, 2, 3):
            a = -(u + 1.264 * i) - 1.264
            if a > x0:
                wall.box(a + .02, a + 1.244, -.01, .016, 7.37, 7.87, "strip_grey")
                for k in range(6):
                    wall.panel(a + .05, a + 1.214, 7.41 + .075 * k, 7.445 + .075 * k, .018, "dark_grey")
    wall.box(-157.7, x1, -.05, .06, 5.45, 6.45, "hall_fascia")
    g = wall.at(0, .06)
    for i in range(21):
        mid = -(DESK_E - PAIR * (i + .5))
        for k, x in ((2 * i + 1, mid - .515), (2 * i + 2, mid + .515)):
            desk_plate(g, x, 5.87, k)
        desk_pair(d, mid - 1.09, mid + 1.09)
        if i < 20:
            scale(d, mid + 1.11, mid + PAIR - 1.11)
        if i % 2:
            wall.box(mid - .15, mid + .15, -.01, .012, 4.80, 5.22, "ramp_dark")
        else:
            wall.panel(mid + .30, mid + .52, 4.90, 5.21, .006, "ink_white")
    pc.door(wall.at(0, .01), -161.6, -160.7, Z + 2.10, 1, "white")
    f = wall.at(0, .06)
    f.art(c.logo("aerocivil"), .34, -99.72, 5.90, .004)                          # end of the fascia: Aerocivil and the operator
    f.panel(-99.42, -98.42, 5.71, 6.11, .003, "white")
    operator(f, -99.36, 5.84, .88, .006)
    # queues in three rows 1.2 m apart with an open end each
    q = c.land(m, 0, Z)
    for u0, u1, rows in ((103.4, 112.6, 3), (114.6, 123.0, 2), (125.0, 132.6, 3), (135.2, 142.9, 3), (144.6, 153.4, 3), (155.9, 160.6, 1)):
        n, pts = max(2, round((u1 - u0) / 1.75)), []
        for j in range(rows):
            us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
            pts += [(-u, (118.45, 117.2, 116.0)[j if rows != 2 else j + 1]) for u in (us if j % 2 else us[::-1])] + [None]
        belts(q, pts)
    white = {"logo_latam_blue": "ink_white", "logo_latam_red": "ink_white"}
    totem(m, 145.9, -114.95, "white", "latam", None, .62, 2.15, [("Salida", .13, 1.45, "ink_grey"), ("Exit", .10, 1.32, "ink_grey")])
    side_board(m, 144.3, "ramp_dark", white, [("Check-in", .13, 1.42), ("Premium", .13, 1.27)], "ink_white")
    side_board(m, 145.65, "white", None, [("Especiales", .11, 1.44), ("Special Assistance", .075, 1.31)], "ink_grey")
    side_board(m, 148.6, "shop_blue", white, [("Asistencia", .12, 1.44), ("Check-in", .12, 1.29)], "ink_white")
    c.ubox(m, 146.75, 147.35, -118.75, -118.25, Z, Z + 1.08, "strip_grey")       # stand of the attendants between them
    totem(m, 131.4, -119.05, "logo_copa", "copa", {"logo_copa": "ink_white", "logo_copa_globe": "ink_white"}, .60, 1.55, [("Check-In", .13, .90, "ink_white"), ("Bag Drop", .10, .74, "ink_white")])
    totem(m, 126.1, -118.95, "plate_wingo", "wingo", None, .52, 2.60, [("Fila", .17, 1.95, "ink_white"), ("General", .17, 1.76, "ink_white"), ("Check-in", .12, 1.55, "ink_yellow")])
    totem(m, 122.6, -119.05, "plate_wingo", "wingo", None, .56, 2.10, [("Fila rápida", .13, 1.50, "ink_white"), ("Express Check-in", .075, 1.36, "ink_yellow")])
    totem(m, 108.6, -119.05, "black", "avianca", None, .74, 2.12, [("viajero", .15, 1.55, "ink_white"), ("preferencial", .15, 1.38, "ink_white"), ("priority customer", .08, 1.22, "ink_white")])
    totem(m, 110.65, -119.05, "white", "avianca", {k: "logo_avianca" for k in ("ink_white",)}, .70, 2.12, [("asistencia", .15, 1.55, "ink_grey"), ("especial", .15, 1.38, "ink_grey"), ("special assistance", .08, 1.22, "ink_grey")])
    totem(m, 112.5, -119.05, "plate_avianca", "avianca", None, .66, 2.12, [("otros", .15, 1.55, "ink_white"), ("servicios", .15, 1.38, "ink_white"), ("other services", .08, 1.22, "ink_white")])
    for i in range(5):
        kiosk(q, -114.6 - 1.35 * i, 119.1)


def side_board(m, u, mat, inks, lines, ink):
    """Board of LATAM beside the queue: it looks at the walkway along the glazing."""
    f = c.land(m, -119.12, Z)
    f.box(-u - .30, -u + .30, -.16, .16, 0, .05, "dark_grey")
    f.box(-u - .21, -u + .21, -.05, 0, .05, 2.02, mat)
    f.art(c.logo("latam", inks), .34, -u, 1.78, .004)
    for body, size, z in lines:
        fit(f, body, size, -u, z, ink, .37)


def arrow(f, a, z, size, turn, b, ink="ink_white"):
    """Thin arrow of the signs; turn 0 = up, 90 = left, 180 = down."""
    t = math.radians(turn)
    p = lambda x, y: (a + x * math.cos(t) - y * math.sin(t), b, z + x * math.sin(t) + y * math.cos(t))
    h, w = size / 2, size * .035
    for (x0, y0), (x1, y1) in (((0, -h), (0, h)), ((-h * .75, h * .25), (0, h)), ((h * .75, h * .25), (0, h))):
        k = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / k * w, (x1 - x0) / k * w
        q = [p(x0 - nx, y0 - ny), p(x1 - nx, y1 - ny), p(x1 + nx, y1 + ny), p(x0 + nx, y0 + ny)]
        f.face(q, ink)


def icon(f, a, z, r, kind, b, ground="ink_white", ink="ink_sign_orange"):
    """Round pictogram of the signs."""
    disc(f, a, z, r, ground, b, 16)
    e, g = b + .002, lambda pts, mat=ink: f.face([(a + x * r, b + .002, z + y * r) for x, y in pts], mat)
    if kind == "plane":
        g([(-.62, -.10), (-.50, -.16), (.60, .22), (.64, .36), (.50, .38)])
        g([(-.05, .06), (.16, .16), (-.20, .62), (-.30, .60)])
        g([(.02, -.04), (.22, .04), (.30, -.42), (.20, -.46)])
    elif kind == "people":
        for x in (-.28, .28):
            f.face([(a + (x + .13 * math.cos(math.pi * i / 4)) * r, e, z + (.48 + .13 * math.sin(math.pi * i / 4)) * r) for i in range(8)], ink)
            g([(x - .18, -.08), (x - .07, -.60), (x + .07, -.60), (x + .18, -.08), (x + .16, .28), (x - .16, .28)])
    elif kind == "cup":
        g([(-.34, .34), (-.24, -.36), (.18, -.36), (.28, .34)])
        g([(.30, .20), (.50, .20), (.46, -.12), (.24, -.16), (.25, -.06), (.38, -.04), (.40, .11), (.29, .11)])
        g([(-.44, -.46), (.38, -.46), (.38, -.54), (-.44, -.54)])
    elif kind == "door":
        g([(-.36, -.52), (.36, -.52), (.36, .54), (-.36, .54)])
        g([(-.24, -.52), (.08, -.40), (.08, .40), (-.24, .44)], ground)
    elif kind == "money":
        words(f, "$", r * 1.7, a, z, ink, e, resolution=2)


def hanging_sign(m, u, v0, v1, kind):
    """Sign across the hall on two rods, printed on both sides: a = orange with the arrow to the gates, c = blue between orange ends, d = the one at the souvenir shop."""
    w, z0, z1 = v1 - v0, 5.90, 6.20
    zm = (z0 + z1) / 2
    for v in (v0 + .32, v1 - .32):
        c.utube(m, (u, v, z1), (u, v, at(VAULT, max(v, -121.5)) - .30), .012, "steel", 5)
    for k, a in ((c.west(m, u - .04), v0), (c.east(m, u + .04), -v1)):
        k.box(a, a + w, -.04, 0, z0, z1, "hang_orange")
        k.box(a - .005, a + w + .005, -.04, .006, z1, z1 + .025, "strip_grey")
        t = lambda body, x, z, cap, wide, ink: letters(k, body, a + x, z, cap, wide, ink, .003, .002, ROUND, 2)
        if kind == "c":
            blue_sign(k, a, w, z0, z1, (180, 180))
            continue
        k.box(a + (.36 if kind == "a" else .30), a + w - (.22 if kind == "a" else 0), -.035, -.005, z0 - .045, z0, "ramp_blue")
        arrow(k, a + .17, zm, .19, 90 if kind == "a" else 0, .003)
        icon(k, a + .47, zm, .088, *(("door", .004, "door_green", "ink_white") if kind == "a" else ("money", .004)))
        x = w - .92
        t("Salidas Nacionales", x - .74, zm + .005, .068, .72, "ink_white")
        t("Departures", x - .36, zm - .085, .050, .34, "sign_pale")
        for i, q in enumerate(("plane", "people", "cup")):
            icon(k, a + x + .11 + .185 * i, zm, .082, q, .004)
        if kind == "a":
            arrow(k, a + w - .15, zm, .17, 0, .003)


def blue_sign(k, a, w, z0, z1, turns):
    """Face of the signs that show two ways: blue field between orange ends with an arrow each."""
    zm, e = (z0 + z1) / 2, .42 if w > 2.5 else .26
    t = lambda body, x, z, cap, wide: letters(k, body, a + x, z, cap, wide, "ink_white", .003, .002, ROUND, 2)
    k.panel(a + e, a + w - e, z0, z1, .002, "ramp_blue")
    for x, turn in zip((e / 2, w - e / 2), turns):
        arrow(k, a + x, zm, .19, turn, .003)
    icon(k, a + e + .16, zm, .085, "plane", .004, ink="ink_sign_blue")
    t("Salidas Nacionales", e + .30, zm + .012, .062, .72)
    t("Departures", e + .30, zm - .075, .045, .32)
    if w > 2.5:
        t("Restaurantes", 1.60, zm + .012, .062, .46)
        t("Restaurants", 1.60, zm - .075, .045, .32)
    for i, q in enumerate(("cup", "people")):
        icon(k, a + w - e - .34 + .20 * i, zm, .085, q, .004, ink="ink_sign_blue")


# letters of a screen in strokes, x and y from 0 to 1: a tenth of the triangles of a typeface, for text 1.5 cm high
STROKES = {
    "A": ((0, 0, .5, 1), (.5, 1, 1, 0), (.2, .36, .8, .36)), "B": ((0, 0, 0, 1), (0, 1, .85, 1), (.85, 1, .85, .53), (0, .53, 1, .53), (1, .53, 1, 0), (1, 0, 0, 0)), "C": ((1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0)),
    "D": ((0, 0, 0, 1), (0, 1, .65, 1), (.65, 1, 1, .7), (1, .7, 1, .3), (1, .3, .65, 0), (.65, 0, 0, 0)), "E": ((1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (0, .52, .8, .52)), "F": ((1, 1, 0, 1), (0, 1, 0, 0), (0, .52, .8, .52)),
    "G": ((1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 1, .45), (1, .45, .55, .45)), "H": ((0, 0, 0, 1), (1, 0, 1, 1), (0, .52, 1, .52)), "I": ((.5, 0, .5, 1),), "J": ((1, 1, 1, 0), (1, 0, 0, 0), (0, 0, 0, .3)),
    "K": ((0, 0, 0, 1), (0, .45, 1, 1), (.3, .6, 1, 0)), "L": ((0, 1, 0, 0), (0, 0, 1, 0)), "M": ((0, 0, 0, 1), (0, 1, .5, .4), (.5, .4, 1, 1), (1, 1, 1, 0)), "N": ((0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)),
    "O": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)), "P": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .5), (1, .5, 0, .5)), "R": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .5), (1, .5, 0, .5), (.45, .5, 1, 0)),
    "S": ((1, 1, 0, 1), (0, 1, 0, .52), (0, .52, 1, .52), (1, .52, 1, 0), (1, 0, 0, 0)), "T": ((0, 1, 1, 1), (.5, 1, .5, 0)), "U": ((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 1, 1)), "V": ((0, 1, .5, 0), (.5, 0, 1, 1)),
    "0": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)), "1": ((.6, 0, .6, 1), (.6, 1, .25, .75)), "2": ((0, 1, 1, 1), (1, 1, 1, .52), (1, .52, 0, .52), (0, .52, 0, 0), (0, 0, 1, 0)),
    "3": ((0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0), (.25, .52, 1, .52)), "4": ((0, 1, 0, .45), (0, .45, 1, .45), (.8, 1, .8, 0)), "5": ((1, 1, 0, 1), (0, 1, 0, .52), (0, .52, 1, .52), (1, .52, 1, 0), (1, 0, 0, 0)),
    "6": ((1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 1, .52), (1, .52, 0, .52)), "7": ((0, 1, 1, 1), (1, 1, .4, 0)), "8": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0), (0, .52, 1, .52)),
    "9": ((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, .52), (0, .52, 1, .52)), ":": ((.5, .2, .5, .32), (.5, .68, .5, .8)), ".": ((.4, 0, .6, 0),)}
ACCENTS = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U"}


def screen_text(f, body, a, z, cap, width, ink, b):
    """Line of a screen from its left end `a`, in strokes."""
    pitch = width / max(1, len(body))
    w, k = min(pitch * .68, cap * .62), cap * .075
    for i, ch in enumerate(body):
        x = a + pitch * i
        lines = STROKES.get(ACCENTS.get(ch, ch), ()) + (((.4, 1.18, .75, 1.38),) if ch in ACCENTS else ())
        for x0, y0, x1, y1 in lines:
            x0, y0, x1, y1 = x + x0 * w, z + y0 * cap, x + x1 * w, z + y1 * cap
            n = math.hypot(x1 - x0, y1 - y0) or 1
            dx, dy = (x1 - x0) / n * k, (y1 - y0) / n * k
            f.face([(x0 - dx + dy, b, y0 - dy - dx), (x1 + dx + dy, b, y1 + dy - dx), (x1 + dx - dy, b, y1 + dy + dx), (x0 - dx - dy, b, y0 - dy + dx)], ink)


def flight_board(m, u, v0, v1, z0, z1, both):
    """Screen on a rod with the flights of BOARD."""
    c.utube(m, (u, (v0 + v1) / 2, z1), (u, (v0 + v1) / 2, at(VAULT, (v0 + v1) / 2) - .30), .02, "dark_grey", 6)
    e = min(.035, (z1 - z0) * .03)
    for k, s in ((c.west(m, u - .06), 1), (c.east(m, u + .06), -1))[:2 if both else 1]:
        a, h, n = s * (v0 + v1) / 2, (v1 - v0) / 3.24, len(BOARD)
        k.box(a - (v1 - v0) / 2, a + (v1 - v0) / 2, -.055, 0, z0, z1, "black")
        k.panel(a - 1.56 * h, a + 1.56 * h, z0 + e, z1 - e, .003, "lamp_board")
        row = (z1 - z0 - 2 * e) / (n + 1.3)
        cap = row * .44
        t = lambda body, x, z, w, ink="ink_yellow": screen_text(k, body, a + x * h, z - cap / 2, cap, w * h, ink, .008)
        for body, x, w in (("AEROLÍNEA", -1.50, .40), ("VUELO", -.86, .23), ("DESTINO", -.42, .30), ("HORA", .20, .18), ("HORA EST.", .50, .32), ("ESTADO", .95, .28), ("PUERTA", 1.32, .22)):
            t(body, x, z1 - e - row * .65, w, "ink_white")
        for i, (name, flight, to, when, state, gate) in enumerate(BOARD):
            z, (plate, tall) = z1 - e - row * (1.8 + i), PLATE[name]
            if i % 2 == 0:
                k.panel(a - 1.56 * h, a + 1.56 * h, z - row / 2, z + row / 2, .005, "board_band")
            k.panel(a - 1.53 * h, a - .98 * h, z - row * .44, z + row * .44, .007, plate)
            k.art(c.logo(name), min(.46 * h, row * .68 / tall), a - 1.255 * h, z, .009, step=.0012)
            for body, x, w in ((flight, -.88, .30), (to, -.42, .036 * len(to)), (when, .20, .20), (when, .56, .20), (state, .92, .036 * len(state)), (gate, 1.40, .030)):
                t(body, x, z, w)


# departures of Palonegro on 25 December 2026 from 14:00 on, read that night in two live lists that agree (Flightradar24 and FlightStats): airline, number, destination and time.
# They publish a gate only for LATAM; what the screen shows beside the others stays empty. Layout, colours and the words of the state: video V4, 141 s
BOARD = [("avianca", "AV8579", "BOGOTÁ", "14:00", "EN SALA", ""), ("latam", "LA4201", "BOGOTÁ", "14:40", "EN SALA", "4"), ("satena", "9R8622", "ARAUCA", "15:00", "EN SALA", ""),
         ("avianca", "AV9821", "CARTAGENA", "15:40", "ITINERARIO", ""), ("avianca", "AV8563", "BOGOTÁ", "16:05", "ITINERARIO", ""), ("avianca", "AV9477", "BOGOTÁ", "16:35", "ITINERARIO", ""),
         ("wingo", "P57630", "SANTA MARTA", "17:16", "ITINERARIO", ""), ("latam", "LA4215", "BOGOTÁ", "17:20", "ITINERARIO", "2"), ("avianca", "AV4801", "BOGOTÁ", "18:25", "ITINERARIO", ""),
         ("wingo", "P57668", "CARTAGENA", "19:54", "ITINERARIO", ""), ("avianca", "AV8519", "BOGOTÁ", "20:30", "ITINERARIO", "")]
PLATE = {"avianca": ("plate_avianca", .227), "latam": ("ink_white", .232), "satena": ("ink_white", .200), "wingo": ("plate_wingo", .266)}             # plate and height of the logo for a width of 1


def hall(m):
    """What is seen through the front glazing: arches and dark ceiling, desks with the plates of the airlines, belts, flight board, shops at the east end."""
    f, r = c.land(m, 0), c.land(m, VR)
    m.flat(c.FF((98.1, VF), (U1, VF), (U1, VR + .1), (98.1, VR + .1)), Z, "hall_floor")
    ceil = [(-v, z - .33) for v, z in VAULT][::-1]                               # growing b = towards the road
    ceil = [(109.0 - .1, at(VAULT, VR) - .33)] + [p for p in ceil if 109.0 < p[0] < 122.6] + [(122.62, at(VAULT, -122.62) - .33)]
    # ceiling: bright strip over each arch; between them dark panels in five fields parted by ivory bands, with small square lamps
    edges = [98.3] + [x for u in AXES for x in (u - .75, u + .75)][:-1] + [186.35]
    span = sorted(ceil)
    zb = lambda b: at(span, b)
    lo, hi, nf, wide = span[0][0], span[-1][0], 5, .45
    field = (hi - lo - wide * (nf - 1)) / nf
    strips = []
    for i in range(nf):
        x = lo + i * (field + wide)
        strips += [(x, x + field, "hall_panel")] + ([(x + field, x + field + wide, "ceiling_band")] if i < nf - 1 else [])
    for i, (u0, u1) in enumerate(zip(edges, edges[1:])):
        if i % 2:
            skin(f, -u1, -u0, ceil, "hall_sky", top=False)
            continue
        for x0, x1, mat in strips:
            part = [(x0, zb(x0))] + [(b, z) for b, z in span if x0 + .05 < b < x1 - .05] + [(x1, zb(x1))]
            skin(f, -u1, -u0, part, mat, top=False)
        for x0, x1, mat in strips:
            if mat == "hall_panel":
                b = (x0 + x1) / 2
                for q in ((.27, .73) if u1 - u0 > 2 else (.5,)):
                    a = -(u0 + (u1 - u0) * q)
                    f.box(a - .17, a + .17, b - .17, b + .17, zb(b) - .045, zb(b) + .02, "lamp_white")
    low = [(-122.42, 6.98), (-121.6, 7.50), (-120.4, 7.98), (-118.2, 8.42), (-115.6, 8.62), (-113.2, 8.62), (-111.0, 8.40), (-108.95, 7.90)]
    front = ([(-v, z) for v, z in low if -v > 119.3] + [(119.2, at(low, -119.2)), (119.2, zb(119.2) + .01)] + [(b, z + .01) for b, z in ceil[1:-1] if b > 119.3]
             + [(122.42, at(VAULT, -122.42) - .32)])
    for u in AXES[:-1]:                                                         # front end with its three holes, the rest in even strips: long slivers took different light
        plate(f, -u, .16, front, "white", [(121.60, 7.90, .14), (120.75, 8.18, .13), (119.80, 8.40, .12)], lambda p, q: p[0] == q[0] == 119.2, .012)
        end = REAR + .02 if u < EAST_WALL else 108.95
        cut = sorted({119.2, end, *(end + (119.2 - end) * i / 12 for i in range(1, 12))})
        for b0, b1 in zip(cut, cut[1:]):
            l0, l1, h0, h1 = at(low, -b0), at(low, -b1), zb(b0) + .01, zb(b1) + .01
            for x, s in ((-u - .08, -1), (-u + .08, 1)):                             # outwards: seen from inside the girder, the bake took some of them for its hollow
                f.face([(x, b1, l1), (x, b0, l0), (x, b0, h0), (x, b1, h1)][::s], "white")
            f.face([(-u - .08, b0, l0), (-u + .08, b0, l0), (-u + .08, b1, l1), (-u - .08, b1, l1)], "white")
    # walls
    pc.wall(r, -173.5, -98.1, 3.45, 8.62, "hall_wall", thickness=.25)
    pc.wall(r, -183.2, -173.5, 6.95, 8.62, "hall_wall", thickness=.25)
    pc.wall(r, -186.35, -183.2, 3.45, 8.62, "hall_wall", thickness=.25)
    pc.wall(c.east(m, 98.3), 109.0, 122.45, 3.45, 8.0, "hall_wall", back=False)
    pc.wall(c.west(m, ENDW), -122.45, -109.0, 3.45, 8.0, "hall_wall", [(-112.78, -109.62, 3.45, Z + 2.48)], back=False)               # behind the door of the security area it is open
    for e, s in ((c.east(m, 98.3), -1), (c.west(m, ENDW), 1)):                    # upper part of the end walls, up to the vault
        q = [(v, at(VAULT, v) - .2) for v in (-122.45, -121.0, -119.5, -117.6, -115.6, -113.4, -111.0, -109.0)]
        q = [(s * v, 0, z) for v, z in [(-122.45, 8.0), (-109.0, 8.0)] + q[::-1]]
        e.face(q if s > 0 else q[::-1], "hall_wall")
    w = c.west(m, ENDW)                                                         # strip window of ten panes high in the east wall
    w.box(-119.64, -111.56, -.02, .03, 7.76, 8.72, "strip_grey")
    for i in range(5):
        for z0, z1 in ((7.80, 8.22), (8.26, 8.68)):
            w.panel(-119.6 + 1.6 * i + .04, -118.0 + 1.6 * i - .04, z0, z1, .036, "skylight")
    check_in(m)
    # flight boards and hanging signs, solved on the video; the box beam at the joint of the building, over the double line of the floor
    for u, v in ((109.6, -117.25), (135.4, -116.80), (181.0, -112.1)):
        flight_board(m, u, v - .465, v + .465, 5.76, 6.28, u < 180)
    flight_board(m, 154.2, -121.10, -119.60, 6.10, 6.95, False)
    for u, v0, kind in ((104.9, -119.25, "a"), (130.6, -119.20, "a"), (153.1, -119.35, "c"), (179.4, -114.35, "d")):
        hanging_sign(m, u, v0, v0 + 2.80, kind)
    c.ubox(m, 154.44, 154.79, -122.40, -REAR + .02, 6.36, 6.72, "white")
    # floor: dark band over the joint at u 134, double line at u 155, posters and trolleys behind the glass, benches
    for u0, u1 in ((133.15, 134.85), (155.02, 155.09), (155.27, 155.34)):
        c.ubox(m, u0, u1, -122.35, -REAR, Z - .01, Z + .004, "terrazzo_dark")
    for u in (107.6, 113.5, 119.6, 126.0, 144.9, 151.6, 170.0):
        k = c.land(m, -121.95, Z)
        k.box(-u - .42, -u + .42, -.03, 0, .06, 2.05, "white")
        k.panel(-u - .38, -u + .38, .95, 1.75, .004, "ramp_blue" if u in (107.6, 144.9) else "frost")
        k.box(-u - .45, -u + .45, -.16, .12, 0, .06, "strip_grey")
    for i in range(9):                                                          # baggage trolleys, one inside the other
        x = c.apron(m, -121.35, Z).at(130.6 + .27 * i, 0)
        for s in (-.27, .27):
            x.tube((0, s, .14), (.95, s, .22), .018, "steel", 5)
            x.tube((0, s, .14), (-.10, s, 1.02), .018, "steel", 5)
            x.tube((.80, s, .0), (.80, s, .16), .05, "rubber", 8)
        x.tube((-.10, -.27, 1.02), (-.10, .27, 1.02), .022, "belt_red", 6)
        x.tube((.95, -.27, .22), (.95, .27, .22), .018, "steel", 5)
    for u in (118.0, 157.0, 169.4):
        pc.seats(c.land(m, -121.2, Z).at(-u, 0, turn=180), 0, 0, 5, "seat_black")
    shops(m)


def front_of_shop(f, a0, a1, z, head, fascia, name, ink, size, font=None, back=2.6, goods=("white",), seed=3, desk=True, stretch=1.0):
    """Shop open to the hall: fascia with its name, white side walls, shelves at the back, desk."""
    f.box(a0, a1, -.25, .03, z + head, z + head + .78, fascia)
    if name:
        words(f, name, size, (a0 + a1) / 2, z + head + .39, ink, .045, font=font, stretch=stretch, resolution=2)
    for a in (a0, a1 - .14):
        f.box(a, a + .14, -.25, .02, z, z + head, fascia)
    r = f.at(0, 0, z)
    r.panel(a0, a1, 0, head + .1, -back, "hall_wall")
    r.face([(a0 + .02, -back, 0), (a0 + .02, 0, 0), (a0 + .02, 0, head), (a0 + .02, -back, head)][::-1], "hall_wall")
    r.face([(a1 - .02, 0, 0), (a1 - .02, -back, 0), (a1 - .02, -back, head), (a1 - .02, 0, head)][::-1], "hall_wall")
    down(r, a0, a1, -back, 0, head, "ceiling")
    for i in range(max(1, round((a1 - a0) / 2.2))):
        n = max(1, round((a1 - a0) / 2.2))
        pc.strip_light(r, a0 + (a1 - a0) * (i + .5) / n, -back * .45, head, 1.1, mat="lamp_white")
    shelves(r, a0 + .2, a1 - .2, .15, head - .35, -back + .01, 5, seed, goods)
    if desk:
        r.box(a0 + (a1 - a0) * .32, a0 + (a1 - a0) * .70, -1.05, -.45, 0, 1.02, "white", "dark_grey")


GOODS = ("red", "yellow", "blue", "white", "green", "orange", "shop_wood", "dark_grey", "plate_latam", "beige")


def shops(m):
    f = c.land(m, -113.9)
    # white block before the wall of the desks: passage with a sign over it, then the leather shop Mario Hernández with its dark front
    f.box(-171.8, -EAST_WALL, -.14, 0, 6.50, 7.0, "hall_wall")
    f.box(-160.7, -EAST_WALL, -.14, 0, 5.72, 6.50, "hall_wall")
    c.ubox(m, EAST_WALL, EAST_WALL + .14, -113.9, VR - .02, Z, 7.0, "hall_wall")
    c.ubox(m, 171.66, 171.8, -113.9, VR - .02, Z, 7.0, "hall_wall")
    c.ubox(m, EAST_WALL, 171.8, -113.88, -REAR + .02, 6.96, 7.0, "hall_wall")
    c.ubox(m, 160.70, 160.84, -113.9, VR - .02, Z, 6.5, "hall_wall")
    k = f.at(0, .06)
    k.box(-160.72, -158.55, -.06, 0, 5.74, 6.05, "hang_orange")
    blue_sign(k, -160.72, 2.17, 5.74, 6.05, (90, -90))
    down(c.land(m, 0), -160.7, -EAST_WALL - .14, 109.02, 113.8, 5.95, "ceiling")
    for v in (110.4, 112.6):
        pc.strip_light(c.land(m, 0), -159.7, v, 5.95, .9, mat="lamp_white")
    r = c.land(m, VR + .02, Z)
    pc.door(r, -160.45, -158.85, 2.10, 2, "white", glass="glass_dark")
    f.box(-171.8, -160.7, -.12, .02, 5.90, 6.50, "shop_dark")
    f.box(-171.8, -169.95, -.12, .02, Z, 5.90, "shop_dark")
    f.box(-161.15, -160.7, -.12, .02, Z, 5.90, "shop_dark")
    f.art(c.logo("mario_hernandez"), 4.75, -166.075, 6.22, .026)
    down(c.land(m, 0), -171.66, -160.84, 109.02, 113.8, 5.92, "ceiling")
    shelves(r, -171.4, -161.1, .25, 2.2, 0, 5, 11, ("shop_wood", "black", "beige", "red", "dark_grey"))
    for u in (162.9, 166.2, 169.5):
        pc.strip_light(c.land(m, 0), -u, 111.6, 5.92, 1.6, mat="lamp_warm")
    for u in (163.4, 165.6, 167.8):                                             # low displays behind the open front
        r.box(-u - .55, -u + .55, 3.6, 4.05, 0, 1.15, "shop_wood", "black")
    r.box(-170.6, -168.6, 2.2, 2.9, 0, .95, "shop_wood", "black")
    # phone accessories and money exchange on the inner wall
    front_of_shop(r, -179.2, -173.6, 0, 2.55, "shop_orange", "", "ink_white", .62, c.DIN, 1.75, GOODS, 7, False)
    r.art(c.logo("zelulab"), 2.1, -176.4, 2.94, .045)
    r.box(-177.6, -175.6, 1.05, 1.75, 0, 1.0, "white")
    disc(r, -176.6, .55, .26, "shop_orange", 1.756, 18)
    a0, a1 = iv(179.35, 183.1)
    r.box(a0, a1, -.25, .03, 2.45, 3.33, "white")
    r.art(c.logo("globo_emblem"), .40, a0 + .40, 2.90, .045)                    # sign and counter after the company's own picture of this office
    r.art(c.logo("globo_cambio"), 2.69, a0 + 2.14, 2.90, .045)
    r.box(a0, a1 - 1.0, -.45, .05, 0, 1.12, "white", "white")
    r.art(c.logo("globo_exchange"), 1.73, a0 + 1.48, .56, .062)
    for line in (((.02, .895), (.98, .82), (1.98, .895), (2.73, .86)), ((.02, .255), (.98, .185), (1.58, .175), (2.73, .305))):          # lit lines, bent as in the picture
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            r.face([(a0 + x0, .054, z0), (a0 + x1, .054, z1), (a0 + x1, .054, z1 + .045), (a0 + x0, .054, z0 + .045)], "lamp_globo")
    r.panel(a0, a1 - 1.0, 1.12, 2.45, -.02, "glass")
    r.box(a1 - 1.0, a1, -.12, .02, 0, 2.45, "white")
    c.room(r, a0, a1 - 1.0, 0, 2.45, 1.4, -.25)
    r.box(a1 - .82, a1 - .18, .015, .03, .55, 1.75, "frost")
    # El Market Colombia fills the end of the hall behind the coloured glass; its corner is cut towards the passage
    w = c.west(m, 180.3, Z)
    w.box(-122.4, -121.0, -.25, .0, 0, 3.4, "hall_wall")
    w.box(-121.75, -121.32, .0, .07, .35, 2.2, "shop_red")                      # red cabinet on the wall beside it
    w.box(-121.0, -114.95, -.25, .03, 2.0, 2.72, "shop_red")
    w.art(c.logo("el_market"), 2.05, -118.725, 2.36, .034), w.art(c.logo("colombia"), 1.35, -116.875, 2.305, .034)
    w.box(-117.1, -116.7, -.25, .02, 0, 2.03, "white")
    w.box(-115.22, -114.95, -.25, .02, 0, 2.03, "white")
    w.box(-121.0, -114.95, -.25, .0, 2.72, 3.4, "hall_wall")
    k = pc.facade(m, c.F(180.3, -114.95), c.F(182.0, -113.25), Z)
    k.box(0, k.length, -.25, .03, 2.0, 2.72, "shop_red")
    k.box(0, k.length, -.25, .0, 2.72, 3.4, "hall_wall")
    k.art(c.logo("el_market"), 1.20, .78, 2.36, .034), k.art(c.logo("colombia"), .79, 1.84, 2.328, .034)
    k.box(0, .25, -.25, .02, 0, 2.03, "white")
    k.box(k.length - .25, k.length, -.25, .02, 0, 2.03, "white")
    s = c.apron(m, -113.25, Z)
    s.box(182.0, 186.3, -.25, .0, 0, 3.4, "hall_wall")
    ap = c.apron(m, 0, Z)
    plan = [(180.3, -122.4), (186.3, -122.4), (186.3, -113.25), (182.0, -113.25), (180.3, -114.95)]                                   # with the cut corner
    ap.face([(*x, 2.52) for x in plan], "ceiling")
    ap.face([(*x, 3.39) for x in plan[::-1]], "deck_grey")
    for u in (182.2, 184.6):
        for v in (-120.6, -117.4):
            pc.strip_light(ap, u, v, 2.52, 1.6, mat="lamp_warm")
    e = c.west(m, 186.2, Z)
    shelves(e, -122.0, -113.6, .15, 2.4, 0, 5, 23, GOODS)
    l = c.apron(m, -122.30, Z)
    l.panel(180.4, 186.2, 0, 2.15, .02, "hall_wall")
    shelves(l, 181.0, 186.0, .15, 2.0, .03, 4, 31, GOODS)
    for u, v in ((182.4, -119.6), (183.9, -117.0), (182.6, -116.4)):
        shelves(ap.at(u, v), -.55, .55, -.02, 1.35, -.02, 3, int(u * 10), GOODS, .34)
    # end of the passage: closed glass doors of the security area
    pc.wall(e.at(0, -.02), -113.25, -109.1, 0, 5.0, "hall_wall", [(-112.8, -109.6, 0, 2.5)], thickness=.12)
    pc.door(e.at(0, -.02), -112.8, -109.6, 2.5, 2, "metal_dark", glass="glass_dark")
    e.panel(-112.8, -109.6, 0, 2.5, -.18, "void")


# ---------------------------------------------------------------------------------- departures hall and passage to the link
def bench(f, a, b, n=4):
    """Beam with n seats of the departures hall that look at +b: shells of grey steel, dark pads, bright arms (V4, 545 to 553 s)."""
    g = f.at(a, b)
    g.box(0, n * .6, .02, .10, .32, .412, "seat_shell")
    for i in range(n):
        x = i * .6 + .03
        g.box(x - .02, x + .56, -.18, .34, .40, .43, "seat_shell")                 # reaches the arms on both sides
        g.panel(x + .04, x + .50, .43, .455, .30, "seat_black")
        up(g, x + .04, x + .50, -.12, .30, .455, "seat_black")
        g.extrude([(-.20, .43), (-.17, .43), (-.31, .92), (-.34, .92)], x, x + .54, "seat_shell")
        g.face([(x + .06, -.182, .50), (x + .48, -.182, .50), (x + .48, -.278, .86), (x + .06, -.278, .86)], "seat_black")
    for i in range(n + 1):
        x = i * .6
        g.box(x - .02, x + .02, -.18, .27, .63, .66, "chrome")
        g.box(x - .02, x + .02, .23, .27, .40, .64, "chrome")
    for x in (.3, n * .6 - .3):
        g.box(x - .03, x + .03, .02, .10, .03, .33, "seat_shell")
        g.box(x - .03, x + .03, -.26, .38, 0, .035, "chrome")


def ceiling_height(v):
    """White ceiling of the departures hall: 6.1 m over the floor at the windows, 7.7 m at the inner side (V4, 547 s)."""
    return ROWS[2] + .03 + (WS - .3 - v) * .108


def windows_inside(m, v1):
    """Inner skin of the wall towards the apron: glass over a white wall, one thick round column behind every second mullion."""
    n = c.land(m, v1)
    top = ceiling_height(v1) + .1
    white = lambda p: (p[0], p[1]) == WHITE_PANE
    cells = [(p, q) for p, q in zip(PANES, PANES[1:]) if p >= OFFICES + 1 and not white((p, q))]
    strips = [(OFFICES + 1.3, WHITE_PANE[0]), (WHITE_PANE[1], PANES[-1])]
    pc.wall(n, -DU + .25, -88.75, 3.45, top, "hall_wall", [(*iv(a, b), 3.45, hi) for a, b, _, hi in SOUTH_DOORS] + [(*iv(*s), SILL, top) for s in strips], thickness=.16, back=False)
    levels = [SILL, *ROWS[:2], top]
    for p, q in cells:
        for i, (lo, hi) in enumerate(zip(levels, levels[1:])):                    # behind the lower rows lies the roof of the hall of the pier: bright panes there, as on the video
            n.panel(-q, -p, lo, hi, -.145, "pane_bright" if i < 2 and p > 91 and q < 131.8 else "glass")
    for u in [x for x in PANES if x > OFFICES + 1 and x not in WHITE_PANE]:
        n.box(-u - .035, -u + .035, -.14, -.04, SILL, top, "frame_light")
    for a, b in strips:
        for z in (SILL + .03, *ROWS[:2]):
            n.box(-b, -a, -.135, -.05, z - .03, z + .03, "frame_light")
    for u in HALL_COLS:
        m.tube((*c.F(u, v1 - .42), 3.55), (*c.F(u, v1 - .42), ceiling_height(v1 - .42) + .05), .32, "hall_column", 14)
    # glazed bays beside door 7: aluminium posts, two leaves stand open
    for a, b, lo, hi in SOUTH_DOORS[1:]:
        mid = (a + b) / 2
        for x in (a + .03, a + .95, mid - .95, mid + .95, b - .95, b - .03):
            n.box(-x - .03, -x + .03, -.15, -.03, lo, hi, "aluminium")
        n.box(-b, -a, -.15, -.03, lo + 2.35, lo + 2.42, "aluminium")
        n.box(-b, -a, -.15, -.03, hi - .06, hi, "aluminium")
        for x0, x1, z0 in ((a, mid - .95, lo), (mid + .95, b, lo), (mid - .95, mid + .95, lo + 2.42)):
            n.sheet([(-x1, -.10, z0), (-x0, -.10, z0), (-x0, -.10, hi), (-x1, -.10, hi)], "glass")
    a, b, lo, hi = SOUTH_DOORS[0]
    for x in (a + .03, b - .03):
        n.box(-x - .03, -x + .03, -.15, .02, lo, hi, "aluminium")
    n.box(-b, -a, -.15, .02, hi - .06, hi, "aluminium")
    letters(n, "7", -b + .42, hi + .16, .32, .19, "ink_grey", .003, .004, None, 2)
    n.panel(-b + .75, -a - .15, hi + .28, hi + .33, .004, "ink_red")                # line of small red text
    # counter of the gate with two screens
    k = c.land(m, v1 - 1.50, Z)
    k.box(-103.7, -102.2, -.35, .35, 0, 1.08, "white", "light_grey")
    for x in (-103.3, -102.7):
        k.box(x - .2, x + .2, -.12, -.09, 1.18, 1.46, "black")
        k.box(x - .02, x + .02, -.12, -.09, 1.07, 1.19, "black")
    k.box(-103.62, -103.2, 1.0, 1.40, 0, .92, "ramp_blue", "black")                  # bin between the counter and the column


HALL_COLS = [90.7 + 6.7 * i for i in range(9)]


def inner_side(m, u0, u1):
    """Inner side of the hall: white wall with dark glass doors, over it a storey that stands .9 m out with a slanted soffit, and on top a band of dark glazing up to the ceiling."""
    f, w = c.apron(m, VI), VI + .9
    head, lip, sill = 6.50, 6.90, 8.27
    stalls = [(122.2, 126.4, Z, 6.25), (127.6, 132.4, Z, 6.35), (140.0, 146.0, Z, 6.35)]
    pc.wall(f, u0, u1, 3.45, head, "hall_wall", stalls, thickness=.10, back=False)
    f.face([(u0, 0, head), (u1, 0, head), (u1, .9, lip), (u0, .9, lip)], "hall_wall")
    g = c.apron(m, w)
    g.panel(u0, u1, lip, sill, 0, "hall_wall")
    up(c.apron(m, 0), u0, u1, w - .10, w, sill, "hall_wall")
    top = ceiling_height(w) + .05
    g.panel(u0, u1, sill, top, -.10, "glass_deep")
    n = round((u1 - u0) / 1.2)
    for i in range(n + 1):
        a = min(max(u0 + (u1 - u0) * i / n, u0 + .03), u1 - .03)
        g.box(a - .022, a + .022, -.10, -.03, sill, top, "dark_grey")
    g.box(u0, u1, -.10, -.02, sill, sill + .05, "dark_grey")
    g.box(104.35, 104.67, 0, .10, 7.08, 7.46, "light_grey")                        # loudspeaker
    for a in [x + 3.2 * k for x in (124.2,) for k in range(7)]:                  # air grilles over the stalls (500 s)
        g.box(a - .70, a + .70, -.01, .015, 7.62, 7.86, "louvre_dark")
    f.panel(u0, 121.0, Z, Z + .10, .012, "hall_floor")                             # skirting of the same terrazzo
    for a, b in ((90.8, 97.3), (97.8, 103.1)):                                   # dark glass doors in aluminium frames
        c.grid(f, a, b, Z, Z + 2.35, round((b - a) / 1.04), 1, .03, "glass_deep", .06, "aluminium")
        for x in [a + (b - a) * (k + .5) / round((b - a) / 1.04) for k in range(round((b - a) / 1.04))]:
            f.tube((x + .38, .09, Z + .85), (x + .38, .09, Z + 1.35), .015, "chrome", 6)
            for z in (Z + .92, Z + 1.28):
                f.box(x + .372, x + .388, -.01, .09, z - .008, z + .008, "chrome")
    # what stands along the wall, from west to east (547 and 545 s)
    f = f.at(0, 0, Z)
    f.box(105.35, 107.25, .20, .77, 0, .95, "desk_wood", "desk_wood")
    f.box(107.30, 109.05, .02, .48, 0, .10, "black")
    for x in (107.30, 109.01):
        for y in (.02, .44):
            f.box(x, x + .04, y, y + .04, .10, 2.05, "black")
    f.box(107.30, 109.05, .02, .48, 2.05, 2.35, "black")
    for z in (.55, .95, 1.35, 1.72):
        f.box(107.34, 109.01, .04, .46, z, z + .025, "black")
    f.panel(107.34, 109.01, .10, 2.05, .025, "black")
    for x, z in ((107.75, .98), (108.55, 1.38), (108.1, .58)):
        f.tube((x, .24, z - .02), (x, .24, z + .22), .08, "gold", 10, .03)
    leaf(f, (107.85, .50, 1.05), (1, 0), .33, 1.05)
    leaf(f, (109.055, .25, .98), (0, 1), .19, 1.05)
    x, y = 108.15, .62                                                          # wooden chair before the shelf
    f.box(x, x + .46, y, y + .46, .42, .47, "desk_wood")
    f.box(x, x + .46, y, y + .04, .47, .92, "desk_wood")
    for p in (x + .01, x + .41):
        for q in (y + .01, y + .41):
            f.box(p, p + .04, q, q + .04, 0, .42, "desk_wood")
    for x in (109.75, 110.2, 110.65):
        f.tube((x, .30, 0), (x, .30, .92), .21, "steel_plate", 16)
        f.tube((x, .30, .92), (x, .30, .95), .19, "dark_grey", 16)
    f.box(111.25, 111.72, -.02, .10, .95, 2.35, "ramp_orange")
    for z in (1.15, 1.6, 2.05):
        f.box(111.20, 111.77, .08, .115, z, z + .06, "black")
    bench(f, 112.2, .42)
    f.box(116.3, 117.15, .25, .29, .05, 2.05, "ramp_blue")
    f.box(116.25, 117.2, .12, .42, 0, .06, "strip_grey")
    for x, z in ((104.4, 2.05), (111.0, 1.95)):
        f.box(x - .16, x + .16, .005, .02, z, z + .36, "ink_green")
    stalls_of(m, f, stalls)


def leaf(f, at, along, width, height):
    """Leaf of golden rods on the shelf: outline, midrib and veins. at: foot (a, b, z); along: direction of its width in (a, b)."""
    p = lambda x, z: (at[0] + along[0] * x, at[1] + along[1] * x, at[2] + z)
    side = [(width * math.sin(math.pi * k / 6) ** .8 * (1 - .25 * k / 6), height * k / 6) for k in range(7)]
    for s in (-1, 1):
        for (x0, z0), (x1, z1) in zip(side, side[1:]):
            f.tube(p(s * x0, z0), p(s * x1, z1), .010, "gold", 4)
        for x, z in side[2:6]:
            f.tube(p(0, z - height * .16), p(s * x, z), .006, "gold", 4)
    f.tube(p(0, -.10), p(0, height), .009, "gold", 4)


def stalls_of(m, f, stalls):
    """Shops of the eastern half, in the order of V4 (553 and 500 s): Moma (bags; no picture shows its letters), Mr. Bono, the big screen, Dogger. The room is cut after the film;
    the plan of the operator (June 2024) has the first two at u 94.6 to 102.9, see research/evidence.md."""
    for a, b, _, hi in stalls:
        h, back = hi - Z, 2.4
        f.panel(a, b, 0, h + .05, -back, "hall_wall")
        f.face([(a, 0, 0), (a, 0, h), (a, -back, h), (a, -back, 0)], "hall_wall")
        f.face([(b, -back, 0), (b, -back, h), (b, 0, h), (b, 0, 0)], "hall_wall")
        up(f, a, b, -back, .01, 0, "hall_floor")
        down(f, a, b, -back, 0, h, "ceiling")
        for x in (a + (b - a) * .25, a + (b - a) * .75):
            pc.strip_light(f, x, -1.1, h, 1.3, mat="lamp_warm")
    (a, b, *_), (p, q, *_), (x0, x1, *_) = stalls
    shelves(f, a + .1, b - .1, .12, 2.25, -2.38, 5, 17, ("beige", "white", "shop_wood", "gold", "dark_grey", "shop_pink"))
    f.box(a + .6, a + 2.6, -1.25, -.75, 0, .95, "shop_wood", "white")
    for x in (a, b - .06):
        f.box(x, x + .06, -.08, .03, 0, 2.62, "aluminium")
    # Mr. Bono: white counter with a green and brown wave, black machines behind it
    f.box(p + .1, q - 1.2, -.75, -.10, 0, 1.10, "white", "light_grey")
    n = 12
    wave = lambda i, z, d: (p + .1 + (q - p - 1.3) * i / n, -.095, z + d * math.sin(i * .62))
    for lo, hi, d, mat in ((.05, .42, .10, "shop_wood"), (.42, .66, .10, "ink_green")):
        for i in range(n):
            f.face([wave(i, lo, 0 if lo < .1 else d), wave(i + 1, lo, 0 if lo < .1 else d), wave(i + 1, hi, d), wave(i, hi, d)], mat)
    f.box(p + .3, q - .3, -2.38, -1.85, 0, .95, "dark_grey", "steel_plate")
    for i, x in enumerate((p + .6, p + 1.5, p + 2.5, p + 3.4)):
        f.box(x, x + (.72 if i % 2 else .5), -2.3, -1.95, .95, 1.36 + .12 * (i % 2), "black")
    f.box(p + .2, q - .2, -2.42, -2.30, 1.85, 2.55, "shop_dark")
    for i in range(3):
        f.panel(p + .45 + 1.35 * i, p + 1.55 + 1.35 * i, 1.94, 2.46, -2.295, "lamp_board")
    # screen of light-emitting diodes on a black foot; what it shows changes, here without letters
    f.box(133.3, 139.0, 0, .16, 0, 2.38, "black")
    f.panel(133.36, 138.94, .34, 2.32, .164, "lamp_ad")
    f.face([(136.15 + 1.75 * math.cos(math.pi * k / 16), .167, .345 + .62 * math.sin(math.pi * k / 16)) for k in range(17)], "belt_red")
    f.box(135.85, 136.45, .166, .17, .60, 1.95, "black")
    f.panel(135.89, 136.41, .66, 1.89, .172, "lamp_screen")
    # Dogger: counter of red corrugated sheet with yellow letters, dark boards with lit menus over the kitchen
    f.box(x0 + .1, x1 - 1.1, -.62, -.04, 0, 1.10, "shop_red", "dark_grey")
    k = int((x1 - x0 - 1.2) / .16)
    for i in range(k):
        x = x0 + .1 + .16 * i
        f.extrude([(-.04, .06), (.0, .08), (.0, 1.06), (-.04, 1.08)], x + .04, x + .12, "shop_red")
    f.art(c.logo("dogger_word"), 2.1, x0 + 2.40, .60, .006)
    f.box(x0 + .2, x1 - .2, -2.38, -1.80, 0, .95, "steel_plate")
    for x, w, z in ((x0 + .5, .6, 1.5), (x0 + 1.5, .9, 1.35), (x0 + 3.0, .6, 1.55), (x0 + 4.2, .8, 1.4)):
        f.box(x, x + w, -2.3, -1.95, .95, z, "black")
    f.box(x0 + .1, x1 - .1, -2.42, -2.28, 1.78, 2.62, "black")
    for i in range(4):
        f.panel(x0 + .30 + 1.38 * i, x0 + 1.50 + 1.38 * i, 1.88, 2.52, -2.275, "lamp_menu")
    # its round sign hangs before the edge of the opening, clear of the soffit (2.92 there); the mark of Mr. Bono stands on the slanted soffit over his counter (500 s)
    x, z, r, n = x0 + 1.0, 2.50, .385, 28
    for d in (-.15, .15):
        f.tube((x + d, .05, z + .34), (x + d, .05, 2.93), .008, "steel", 5)
    for i in range(n):                                                          # edge of the sign, .04 thick
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        f.face([(x + r * math.cos(t), b, z + r * math.sin(t)) for t, b in ((a0, .07), (a0, .03), (a1, .03), (a1, .07))], "steel")
    disc(f, x, z, r, "white", .07, n)
    f.face([(x + r * math.cos(math.tau * k / n), .03, z + r * math.sin(math.tau * k / n)) for k in range(n)][::-1], "white")
    f.art(c.logo("dogger"), .77, x, z, .076)
    m.art(c.logo("mr_bono"), 1.0, (*c.F(p + .75, VI + .39), Z + 2.90 + .39 * .444 - .012), c.V, lean=-66.0)


def departures(m):
    """Waiting hall south of the check-in hall, after V4 (500, 545, 547 and 553 s). The green door (2.1 m high) and the mullions known from outside give the scale of 547 s (camera at u 120.2, v -88.7, 1.6 m over the
    floor, 10.45 degrees off the axis): 15 m between the windows and the inner wall, 31 m from the west end to the glass doors in the middle, columns every 6.7 m, a ceiling that rises from 6.1 m to 7.7 m. What lies east of those doors is known from 500 and 553 s only."""
    ap = c.apron(m, 0)
    u0, u1, v1, west = 88.75, DU - .25, WS - .3, 97.0
    zc = ceiling_height
    m.flat(c.FF((u0, VI - .02), (u1, VI - .02), (u1, WS - .14), (u0, WS - .14)), Z, "hall_floor")
    for a, b in ((64.45, 66.85), *(q[:2] for q in SOUTH_DOORS)):                  # through the doors up to the floor of the pier
        m.flat(c.FF((a, WS - .14), (b, WS - .14), (b, WS), (a, WS)), Z, "hall_floor")
    # ceiling: white border, two sunken fields of dark metal panels with round lamps, grilles along the windows
    inner = VI + .8
    fields = [(89.6, 120.1, -89.5, -78.2), (122.0, 146.4, -89.5, -78.2)]
    lid = lambda a, b, p, q, mat, dz=0.0: ap.face([(a, p, zc(p) + dz), (b, p, zc(p) + dz), (b, q, zc(q) + dz), (a, q, zc(q) + dz)], mat)
    lid(u0, u1, inner, -89.5, "hall_ceiling")
    lid(u0, u1, -78.2, v1 + .145, "hall_ceiling")
    for a, b in ((u0, 89.6), (120.1, 122.0), (146.4, u1)):
        lid(a, b, -89.5, -78.2, "hall_ceiling")
    for a, b, p, q in fields:
        lid(a, b, p, q, "hall_field", .12)
        for x, y, r, s in ((a, a, q, p), (b, b, p, q), (a, b, p, p), (b, a, q, q)):
            ap.face([(x, r, zc(r)), (y, s, zc(s)), (y, s, zc(s) + .12), (x, r, zc(r) + .12)][::-1], "hall_ceiling")
        for i in range(round((b - a) / 3.05)):
            for j in range(4):
                v = p + 1.5 + 2.75 * j
                pc.downlight(ap, a + 1.5 + 3.05 * i, v, zc(v) + .105, .11, "lamp_white")
    for i in range(17):
        u = 91.6 + 3.215 * i
        v = v1 - .75
        ap.face([(u - .45, v - .12, zc(v - .12) - .008), (u + .45, v - .12, zc(v - .12) - .008), (u + .45, v + .12, zc(v + .12) - .008), (u - .45, v + .12, zc(v + .12) - .008)], "louvre_dark")
    for i in range(17):                                                         # round lamps in the white strip along the inner side
        pc.downlight(ap, 91.6 + 3.215 * i, -90.3, zc(-90.3) - .01, .09, "lamp_white")
    windows_inside(m, v1)
    inner_side(m, u0, u1)
    # west end: white wall up to the ceiling; before it a white block with a fascia, at its left the way to the link of the pier, at its right an aisle with a green door
    k, z1 = c.east(m, u0), zc(inner) + .05
    pc.wall(k, -v1, -VI, 3.45, z1, "hall_wall", [(76.95, 79.95, Z, 6.20)], thickness=.03, back=False)
    b0, b1, front = -87.6, -80.0, c.east(m, west)
    front.panel(-b1, -b0, Z - .02, 6.32, 0, "hall_wall")
    c.land(m, b0).panel(-west, -u0, Z - .02, 6.32, 0, "hall_wall")
    c.apron(m, b1).panel(u0, west, Z - .02, 6.32, 0, "hall_wall")
    g = c.east(m, west + .4)
    lip = -88.3
    g.panel(-v1, -lip, 6.28, 7.20, 0, "hall_wall")
    down(ap, u0, west + .4, b1, v1, 6.28, "hall_ceiling")
    down(ap, west - .01, west + .4, b0, b1, 6.28, "hall_ceiling")
    down(ap, u0, west + .4, lip, b0 + .01, 6.28, "hall_ceiling")
    up(ap, u0, west + .4, lip, v1, 7.20, "hall_ceiling")
    c.land(m, lip).panel(-west - .4, -u0, 6.28, 7.20, 0, "hall_wall")
    for u in (91.2, 94.8):
        pc.downlight(ap, u, -78.9, 6.27, .10, "lamp_white")
    front = front.at(0, 0, Z)
    front.panel(-b1, -b0, 0, .10, .012, "hall_floor")
    # what hangs under the fascia: screen, exit sign; on the wall a grey mark; two screens on posts before the belts; green and red machine with the board over them
    front.box(77.45, 78.30, -.30, -.24, 2.16, 2.66, "black")
    front.panel(77.49, 78.26, 2.20, 2.62, -.235, "lamp_screen")
    front.box(78.62, 78.92, -.12, -.10, 2.22, 2.66, "ink_green")
    front.box(82.35, 82.80, .004, .012, 1.95, 2.35, "strip_grey")
    for a in (80.9, 82.4):
        front.box(a - .16, a + .16, 2.98, 3.02, 0, .04, "black")
        front.box(a - .02, a + .02, 2.98, 3.02, .04, 2.05, "dark_grey")
        front.box(a - .24, a + .24, 2.97, 3.03, 2.05, 2.42, "black")
        front.panel(a - .21, a + .21, 2.08, 2.39, 3.035, "lamp_board")
    front.box(85.85, 86.40, .02, .60, 0, 1.45, "ink_green")
    front.panel(85.93, 86.32, .75, 1.35, .605, "lamp_board")
    front.box(85.80, 86.45, .01, .05, 1.55, 2.45, "ink_green")
    front.panel(85.86, 86.39, 1.70, 2.38, .055, "white")
    front.box(86.72, 87.42, .02, .78, 0, 1.92, "shop_red")
    front.panel(86.82, 87.18, .75, 1.72, .785, "lamp_board")
    k = k.at(0, 0, Z)
    k.box(90.20, 91.80, -.01, .03, 0, 2.12, "door_green")
    k.box(90.98, 91.02, .03, .035, .02, 2.10, "black")
    for x in (90.35, 90.95, 91.45):
        k.box(x - .20, x + .20, .01, .035, 2.22, 2.44, "ink_green")
    k.panel(87.61, 91.89, 0, .10, .012, "hall_floor")
    k.box(89.0, 89.2, .02, .10, .95, 1.35, "belt_red")
    # east end: closed doors to the square block, supposed
    e = c.west(m, u1)
    pc.wall(e, VI, v1, 3.45, z1, "hall_wall", thickness=.03, back=False)
    c.grid(e, -91.6, -88.2, Z, Z + 2.35, 3, 1, .03, "glass_deep", .06, "aluminium")
    e.panel(VI, v1, Z, Z + .10, .012, "hall_floor")
    # glass partition with the open doors
    k = c.east(m, 121.0, Z)
    p, q = -v1 + .84, -VI
    posts = [q - .03, q - 1.0, q - 2.0, q - 4.2] + [p + .03 + (q - 4.2 - p) * i / 6 for i in range(6)]
    for x in posts:
        k.box(x - .03, x + .03, -.05, .05, 0, 3.28, "aluminium")
    for z in (2.32, 3.24):
        k.box(p, q, -.05, .05, z, z + .06, "aluminium")
    for x0, x1, z0 in ((p, q - 4.2, 0), (q - 2.0, q, 0), (q - 4.2, q - 2.0, 2.38)):
        k.sheet([(x0, 0, z0), (x1, 0, z0), (x1, 0, 3.24), (x0, 0, 3.24)], "glass")
    for x, s in ((q - 2.0, 1), (q - 4.2, 1)):                                      # two leaves that stand open towards the east
        o = c.apron(m, -x, Z)
        for a in (121.06, 121.98):
            o.box(a, a + .06, -.03, .03, .02, 2.30, "aluminium")
        for z in (.02, 2.24):
            o.box(121.06, 122.04, -.03, .03, z, z + .06, "aluminium")
        o.sheet([(121.1, 0, .08), (122.0, 0, .08), (122.0, 0, 2.24), (121.1, 0, 2.24)], "glass")
        o.tube((121.92, -.06, .85), (121.92, -.06, 1.35), .015, "chrome", 6)
        for z in (.92, 1.28):
            o.box(121.912, 121.99, -.068, -.052, z - .008, z + .008, "chrome")
            o.box(121.975, 121.99, -.068, .0, z - .008, z + .008, "chrome")
    # orange sign across the aisle (553 s)
    for h, s in ((c.east(m, 126.7, Z), -1), (c.west(m, 126.6, Z), 1)):
        x0, x1 = sorted((-s * 87.6, -s * 91.0))
        h.box(x0, x1, -.05, 0, 2.95, 3.30, "hang_orange")
        for i in range(4):
            disc(h, x1 - .35 - .42 * i, 3.125, .11, "ink_white", .004, 14)
    for v in (-88.2, -90.4):
        c.utube(m, (126.65, v, Z + 3.29), (126.65, v, ceiling_height(v) + .02), .012, "steel", 5)
    # seats: rows of the western half look west, between the windows and an aisle of 4.6 m; the eastern ones stand along the windows
    for i in range(9):
        for v in (-87.45, -84.80, -82.15):
            bench(c.west(m, 116.2 - 1.8 * i, Z), v, 0)
    for u in (124.6, 127.4, 130.2, 133.0, 135.8, 138.6, 141.4):
        for v in (-80.6, -83.4):
            if not (v == -80.6 and 123.0 < u < 129.0):
                bench(c.land(m, v, Z), -u - 2.4, 0)
    for u0_, u1_, v0_, v1_ in ((122.6, u1, -87.7, -87.25), (122.6, 123.05, -87.26, -79.2)):                # dark lines in the floor (500 s)
        c.ubox(m, u0_, u1_, v0_, v1_, Z - .01, Z + .004, "terrazzo_dark")
    belts(c.east(m, 0, Z), [(79.6, 98.4), (82.0, 98.4), (84.4, 98.4), None, (79.6, 99.6), (82.0, 99.6), (84.4, 99.6)])
    # passage from the link of the pier to the hall, inside the west block
    p0, p1, q0, q1, h = 63.3, u0 + .02, -80.4, WS - .28, 6.60
    m.flat(c.FF((p0, q0), (p1, q0), (p1, WS - .14), (p0, WS - .14)), Z, "hall_floor")
    down(ap, p0, p1, q0, q1, h, "ceiling")
    pc.wall(c.apron(m, q0), p0, p1, 3.45, h + .02, "hall_wall", thickness=.05)
    pc.wall(c.east(m, p0), -q1, -q0, 3.45, h + .02, "hall_wall", thickness=.05)
    pc.wall(c.west(m, p1), q0, q1, 3.45, h + .02, "hall_wall", [(-79.95, -76.95, Z, 6.20)], thickness=.03, back=False)
    pc.wall(c.land(m, q1), -p1, -p0, 3.45, h + .02, "hall_wall", [(*iv(64.45, 66.85), 3.45, 6.20)], thickness=.12, back=False)
    for i in range(7):
        pc.strip_light(ap, 65.6 + 3.6 * i, -78.1, h, 1.3)


ROOMS = (("Terminal_mostradores", hall), ("Terminal_salidas", departures))
SHELL = (("Terminal_anden", pavement), ("Terminal_escalera", front_stairs), ("Terminal_fachada", facade), ("Terminal_marquesina", canopy), ("Terminal_cubiertas", roofs), ("Terminal_mastiles", masts),
         ("Terminal_bloque_oeste", west_block))


def build(ap, b):
    for name, make in ROOMS if b.get("inside") else SHELL:                       # the rooms have an atlas of their own: seen from two metres, not from twenty
        m = Mesh(name, b["name"])
        make(m)
        m.done(smooth=38)
