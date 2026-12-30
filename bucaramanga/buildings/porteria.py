"""Gate house west of the terminal: vaulted sheet canopy over the access lane, hut with a shop window, sliding gate, brick wall and the yellow posts of the hatched area.

Solved on two Street View pictures of August 2023 and a frame of a traveller's video (+-0.6 m). The west end and the inside of the hut are supposed."""
import math

import common as c
from aptkit import pieces as pc
from aptkit.mesh import Mesh

F0 = c.F0
g = c.ground_uv
ROOF = [(111.6, 6.95), (112.5, 7.03), (113.7, 7.06), (115.0, 6.98), (116.3, 6.79), (117.6, 6.50), (118.8, 6.14), (119.8, 5.82)]      # (-v, z)
U0, U1 = 36.3, 56.6


def rib(f, a, w, h, mat):
    a0, a1 = a - w / 2, a + w / 2
    for (b0, z0), (b1, z1) in zip(ROOF, ROOF[1:]):
        z0, z1 = z0 - .055, z1 - .055
        f.face([(a0, b0, z0 - h), (a1, b0, z0 - h), (a1, b1, z1 - h), (a0, b1, z1 - h)], mat)
        f.face([(a0, b0, z0 - h), (a0, b1, z1 - h), (a0, b1, z1), (a0, b0, z0)], mat)
        f.face([(a1, b1, z1 - h), (a1, b0, z0 - h), (a1, b0, z0), (a1, b1, z1)], mat)
    for (b, z), k in ((ROOF[0], 1), (ROOF[-1], 0)):
        q = [(a0, b, z - .055 - h), (a1, b, z - .055 - h), (a1, b, z - .055), (a0, b, z - .055)]
        f.face(q[::-1] if k else q, mat)


def words(f, body, size, a, z, mat, b=0.0, depth=0.0, **k):
    f.text(body, size, a, z, mat, b, depth, bold=.010, **k)


def diamond(f, a, z, r, mat, ink=None, b=.0):
    """Square traffic sign standing on its corner, grey behind."""
    p = [(a, z - r), (a + r, z), (a, z + r), (a - r, z)]
    k = [(a, z - r * .88), (a + r * .88, z), (a, z + r * .88), (a - r * .88, z)]
    f.face([(x, b + .012, y) for x, y in p], "black")
    f.face([(x, b + .015, y) for x, y in k], mat)
    f.face([(x, b, y) for x, y in p][::-1], "strip_grey")
    for i in range(4):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % 4]
        f.face([(x0, b, y0), (x1, b, y1), (x1, b + .012, y1), (x0, b + .012, y0)][::-1], "black")
    if ink == "hump":
        f.face([(a - .24, b + .018, z - .07), (a + .24, b + .018, z - .07), (a + .15, b + .018, z + .03), (a + .05, b + .018, z + .07), (a - .05, b + .018, z + .07), (a - .15, b + .018, z + .03)], "ink_black")
    if ink == "person":
        f.face([(a + .04 * math.cos(math.pi * i / 5), b + .018, z + .15 + .04 * math.sin(math.pi * i / 5)) for i in range(10)], "ink_black")
        f.face([(a - .05, b + .018, z - .05), (a + .05, b + .018, z - .05), (a + .05, b + .018, z + .10), (a - .05, b + .018, z + .10)], "ink_black")
        for s in (-1, 1):
            f.face(sorted_quad([(a + s * .01, z - .05), (a + s * .05, z - .05), (a + s * .10, z - .20), (a + s * .06, z - .20)], b + .018), "ink_black")


def sorted_quad(p, b):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))
    return [(x, b, y) for x, y in (p if area > 0 else p[::-1])]


def build(ap, b):
    m = Mesh("Porteria_cubierta", b["name"])
    f = c.land(m, 0)                                                             # a = -u, b = -v
    pc.roof_sheet(f, -U1, -U0, ROOF, .055, "roof_grey", "panel_white", "white", ribs=False)
    pc.roof_ribs(f, -U1 + .05, -U0 - .05, ROOF, "roof_grey", .52, .04, .12)
    for v, top in ((119.4, 5.87), (111.95, 6.90)):
        f.box(-U1 + .06, -U0 - .06, v - .07, v + .07, top - .30, top, "white")
    for u in (56.45, 50.5, 44.5, 40.5, 36.45):
        rib(f, -u, .12, .20, "white")
    for i in range(1, 14):
        rib(f, -(U0 + (U1 - U0) * i / 14), .045, .06, "white")
    for u, v, top in ((56.42, -119.4, 5.70), (56.0, -112.0, 6.66), (44.6, -119.4, 5.70), (44.4, -112.0, 6.66), (39.2, -119.4, 5.70), (40.8, -113.35, 6.98)):
        c.utube(m, (u, v, F0), (u, v, top), .17, "white", 18)
        c.ubox(m, u - .28, u + .28, v - .28, v + .28, F0, g(u, v) + .28, "concrete_light")
    for u, v in ((52.5, -114.6), (48.0, -114.6)):                                 # lamps under the ridge
        pc.strip_light(f, -u, -v, 6.95, 1.2)

    # hut: window and door look east, to the lane; parapet with a flat roof behind it
    h0, h1, v0, v1, top = 36.6, 44.6, -119.46, -111.6, 3.73
    e = c.east(m, h1)
    win, gate = (112.42, 117.06, .62, 3.15), (117.98, 118.95, .20, 2.64)
    pc.wall(e, -v1, -v0, F0, top, "wall_white", [win, gate], thickness=.18)
    e.panel(win[0], win[1], win[2], win[3], -.09, "glass")
    for x in (win[0] + .025, 113.65, 115.5, win[1] - .025):
        e.box(x - .025, x + .025, -.12, -.06, win[2], win[3], "metal_white")
    for z in (win[2] + .025, 2.60, win[3] - .025):
        e.box(win[0], win[1], -.115, -.065, z - .025, z + .025, "metal_white")
    c.room(e, *win, 2.8, -.20, lamps=2)
    for i in range(3):
        e.box(113.0 + 1.35 * i, 114.1 + 1.35 * i, -2.3, -1.5, .62, 1.45, "strip_grey", "dark_grey")
    pc.door(e.at(0, 0, gate[2]), gate[0], gate[1], gate[3] - gate[2], 1, "metal_grey")
    e.box(gate[0] - .15, gate[1] + .15, -.05, .75, F0, gate[2] + .01, "concrete")      # step of the door
    e.box(118.29, 118.75, -.01, .02, 2.77, 3.08, "white")
    words(e, "A1", .27, 118.52, 2.925, "ink_black", .024, font=c.DIN)
    pc.wall(c.land(m, v0), -h1, -h0, F0, top, "wall_white", thickness=.18)
    pc.wall(c.apron(m, v1), h0, h1, F0, top, "wall_white", thickness=.18)
    pc.wall(c.west(m, h0), v0, v1, F0, top, "wall_white", thickness=.18)
    c.uprism(m, [(h0 + .16, v0 + .16), (h1 - .16, v0 + .16), (h1 - .16, v1 - .16), (h0 + .16, v1 - .16)], 3.30, 3.55, "strip_grey", "deck_dark")
    e.box(117.27, 117.83, -.01, .02, .84, 2.04, "red")                            # red and white plate between the window and the door
    for i in range(4):
        z = .86 + .205 * i
        e.face([(117.29, .024, z), (117.81, .024, z + .42), (117.81, .024, z + .53), (117.29, .024, z + .11)], "white")
    m.done(smooth=38)

    m = Mesh("Porteria_cierres", b["name"])
    # sliding gate of brown vertical bars
    s = c.land(m, -111.8)
    lo, hi = .13, 2.71                                                              # the ground is level along the rail, .05 (tools/relieve.py)
    for i in range(91):
        a = -55.44 + 10.6 * i / 90
        s.box(a - .016, a + .016, -.016, .016, lo, hi, "gate_brown")
    for z in (lo, lo + .55, hi - .06):
        s.box(-55.48, -44.80, -.03, .03, z, z + .07, "gate_brown")
    for a in (-55.45, -52.7, -50.1, -47.4, -44.84):
        s.box(a - .04, a + .04, -.035, .035, lo, hi + .02, "gate_brown")
    for a in (-55.0, -45.3):
        s.tube((a, -.03, .11), (a, .03, .11), .07, "metal_dark", 12)
    c.ubox(m, 44.7, 55.6, -111.83, -111.77, F0, .07, "metal_dark")                # rail, 2 cm over the ground
    s.box(-52.07, -51.61, .0, .05, 2.09, 2.55, "sign_orange")
    s.tube((-51.84, .05, 2.32), (-51.84, .056, 2.32), .13, "ink_black", 16)
    s.tube((-51.84, .055, 2.32), (-51.84, .060, 2.32), .075, "sign_orange", 16)
    for u, v in ((46.4, -113.1),):                                                # black bollard beside the lane
        c.utube(m, (u, v, F0), (u, v, g(u, v) + .62), .16, "black", 14)
        c.utube(m, (u, v, g(u, v) + .60), (u, v, g(u, v) + .66), .18, "black", 14, .10)
    # bars between the hut and the brick wall
    k = pc.facade(m, c.F(47.2, -122.35), c.F(44.6, -119.40))
    if (c.F(60, -110)[0] - k.origin[0]) * k.w[0] + (c.F(60, -110)[1] - k.origin[1]) * k.w[1] < 0:
        k = pc.facade(m, c.F(44.6, -119.40), c.F(47.2, -122.35))
    count = 29
    for i in range(count + 1):
        k.box(k.length * i / count - .016, k.length * i / count + .016, -.016, .016, .10, 2.95, "rail_grey")
    for z in (.32, 2.70):
        k.box(0, k.length, -.02, .02, z, z + .05, "rail_grey")
    k.box(0, k.length, -.10, .10, F0, .22, "concrete")
    # brick wall and its low continuation with framed mesh
    high, low = [(47.2, -122.35), (46.95, -129.2)], [(46.95, -129.2), (46.9, -132.5), (46.85, -135.6)]
    side = lambda p, q: next(w for w in (pc.facade(m, c.F(*p), c.F(*q)), pc.facade(m, c.F(*q), c.F(*p))) if w.w[0] * c.U[0] + w.w[1] * c.U[1] > 0)
    w = side(*high)
    w.box(0, w.length, -.20, 0, F0, 3.16, "brick_red")
    w.box(-.03, w.length + .03, -.24, .04, 3.16, 3.24, "concrete_dark")
    for a in (0, w.length):
        w.box(a - .14, a + .14, -.25, .05, F0, 3.26, "concrete")
    for p, q in zip(low, low[1:]):
        w = side(p, q)
        w.box(0, w.length, -.18, 0, F0, .62, "brick_red")
        w.box(0, w.length, -.21, .03, .62, .70, "concrete_light")
        for a in (0, w.length):
            w.box(a - .10, a + .10, -.22, .06, F0, 3.25, "concrete")
        w.sheet([(.10, -.09, .74), (w.length - .10, -.09, .74), (w.length - .10, -.09, 3.14), (.10, -.09, 3.14)], "chainlink")
        for z in (.74, 3.14):
            w.tube((.08, -.09, z), (w.length - .08, -.09, z), .025, "rail_grey", 6)
        for a in (.12, w.length - .12):
            w.tube((a, -.09, .68), (a, -.09, 3.16), .025, "rail_grey", 6)
    # traffic signs and the flexible posts along the hatched area
    for (u, v), z, mat, ink in (((56.1, -120.06), 2.64, "sign_orange", "hump"), ((46.44, -119.66), 2.94, "gate_yellow", "person")):
        t = c.land(m, v)
        t.tube((-u, 0, F0), (-u, 0, z + .42), .025, "strip_grey", 8)
        diamond(t, -u, z, .42, mat, ink, .026)
    posts = [(51.72, -125.9 - 1.25 * i) for i in range(7)] + [(51.75, -125.0), (52.15, -124.95), (52.0, -125.35)]
    for u, v in posts:
        z = g(u, v)
        c.utube(m, (u, v, F0), (u, v, z + .03), .10, "gate_yellow", 10)
        c.utube(m, (u, v, z), (u, v, z + .76), .04, "gate_yellow", 8)
        for h in (.45, .60):
            c.utube(m, (u, v, z + h), (u, v, z + h + .06), .0415, "white", 8, caps=False)
    m.done(smooth=38)
