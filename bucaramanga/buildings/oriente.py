"""East side: generator yard (white hut with louvred doors, two sets in metal enclosures with their exhaust stacks), low white cargo building, gate A1 with its brick wall, white building
behind the gate and white house on top of the road cut. Plans: satellite picture of 2026 corrected for its tilt; faces: Street View of August 2023, five cameras.
See research/notes_hangares.md."""
import math

from aptkit import geom
from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c
import hangares as h
import servicios as sv

LOW = -.9


def two(f, a0, a1, mid, top, holes=(), low=LOW, dado="hg_dado", mat="hg_block", thickness=.16):
    """Wall with a painted lower band up to mid."""
    cut = lambda z0, z1: [(p, q, max(r, z0), min(s, z1)) for p, q, r, s in holes if r < z1 - .001 and s > z0 + .001]
    pc.wall(f, a0, a1, low, mid, dado, cut(low, mid), thickness=thickness)
    pc.wall(f, a0, a1, mid, top, mat, cut(mid, top), thickness=thickness)


def plate(m, outline, z0, z1, mat, top, grow=0.0):
    """Flat roof slab with its fascia; outline in (u, v)."""
    m.prism(geom.ccw(c.FF(*outline)), z0, z1, mat, top, bottom=True)


rect = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def outlet(f, a, z):
    """Red fire brigade connection: plate, stub and two capped mouths."""
    f.box(a - .16, a + .16, -.01, .02, z - .14, z + .14, "hg_hydrant")
    f.tube((a, 0, z), (a, .15, z), .055, "hg_hydrant", 8)
    for s in (-1, 1):
        f.tube((a, .12, z), (a + s * .13, .27, z - .05), .045, "hg_hydrant", 8)
        f.tube((a + s * .125, .265, z - .048), (a + s * .15, .30, z - .058), .058, "hg_hydrant", 8)


# ------------------------------------------------------------------------------------------------------ generator yard
def planta(m):
    """White hut: three pairs of louvred doors to the north, louvred window to the east, flat roof with a low rim, brown paving at the doors."""
    u0, u1, v0, v1, top = 241.7, 252.3, -98.7, -93.8, 3.2
    f = sv.sides(m, u0, u1, v0, v1, 0)
    doors = [(-252.0, -250.1, .06, 2.25), (-247.9, -246.0, .06, 2.25), (-243.9, -242.0, .06, 2.25)]
    win = (93.95, 95.6, 1.0, 2.4)
    for g, a0, a1, holes in ((f[0], -u1, -u0, doors), (f[1], u0, u1, []), (f[2], v0, v1, []), (f[3], -v1, -v0, [win])):
        pc.wall(g, a0, a1, LOW, top - .30, "hg_block", holes, thickness=.18)
    for a0, a1, z0, z1 in doors:
        am = (a0 + a1) / 2
        for p, q in ((a0, am - .02), (am + .02, a1)):
            pc.louvre(f[0], (p, q, z0, z1), "light_grey", pitch=.13)
        f[0].box(am - .02, am + .02, -.07, .02, z0, z1, "metal_grey")
        f[0].box(am + .07, am + .10, .015, .06, 1.0, 1.18, "metal_dark")
    pc.louvre(f[3], win, "light_grey", pitch=.13)
    outlet(f[0], -244.95, .98)
    outlet(f[3], 96.5, .95)
    pc.parapet_roof(m, geom.ccw(c.FF(*rect(u0, u1, v0, v1))), top - .30, top, "hg_block", "hg_flat", "soffit", "hg_wall", width=.30, sunk=.12)
    c.uprism(m, [(242.2, -98.75), (252.2, -98.75), (252.3, -99.35), (250.6, -99.85), (247.4, -100.1), (244.4, -99.8), (242.2, -99.2)], -.4, .05, "concrete_old", "hg_paver")


def stack(m, u, v, z0, z1, r, reach):
    """Exhaust stack that leans out to the north at its mouth."""
    c.utube(m, (u, v, z0 - .04), (u, v, z0 + .07), r + .09, "hg_stack", 12)
    R = reach * 1.15                                                            # elbow of 60 degrees in six pieces
    line = [(*c.F(u, v), z0), (*c.F(u, v), z1 - reach * 1.45)]
    line += [(*c.F(u, v - R * (1 - math.cos(math.radians(k * 10)))), z1 - reach * 1.45 + R * math.sin(math.radians(k * 10))) for k in range(1, 7)]
    line.append((*c.F(u, v - reach), z1))
    m.pipe(line, r, "hg_stack", 14)


def contenedor(m):
    """Generator set in a blue-grey enclosure: two louvred panels at each end, plain band below, black base, bent stack."""
    u0, u1, v0, v1, top = 249.1, 255.3, -104.5, -101.85, 3.05
    c.ubox(m, u0 - .12, u1 + .12, v0 - .12, v1 + .12, LOW, .06, "concrete_old", "concrete_light")
    c.ubox(m, u0 + .03, u1 - .03, v0 + .03, v1 - .03, .05, .24, "hg_stack")
    f = sv.sides(m, u0, u1, v0, v1, 0)
    for g, a0, a1, ends in ((f[0], -u1, -u0, False), (f[1], u0, u1, False), (f[2], v0, v1, True), (f[3], -v1, -v0, True)):
        w = a1 - a0
        holes = [(a0 + .13, a0 + w / 2 - .04, .98, 2.88), (a0 + w / 2 + .04, a1 - .13, .98, 2.88)] if ends else [(a0 + .5, a0 + 1.7, 1.5, 2.7), (a1 - 1.7, a1 - .5, 1.5, 2.7)]
        pc.wall(g, a0, a1, .20, top, "hg_louvre", holes, thickness=.13)
        for q in holes:
            pc.louvre(g, q, "hg_louvre", pitch=.12)
        if not ends:                                                            # service doors between the louvres
            for k in range(3):
                x = a0 + 1.95 + k * (w - 3.9) / 3
                g.box(x + .03, x + (w - 3.9) / 3 - .03, -.01, .03, .42, 2.78, "hg_louvre")
                g.box(x + .12, x + .17, .02, .07, 1.35, 1.6, "metal_dark")
        else:
            g.box(a0 + .10, a1 - .10, -.01, .02, .34, .88, "hg_louvre")
    c.ubox(m, u0 - .05, u1 + .05, v0 - .05, v1 + .05, top - .01, top + .08, "hg_louvre", "hg_white")
    stack(m, 253.7, -104.05, top + .07, 7.2, .165, .55)


def azul(m):
    """Second set: teal enclosure on a black base, sky-blue lid, lower radiator end with its own stack."""
    u0, u1, v0, v1, top = 246.3, 251.9, -108.6, -105.5, 2.72
    c.ubox(m, u0 - .12, u1 + .12, v0 - .12, v1 + .12, LOW, .06, "concrete_old", "concrete_light")
    c.ubox(m, u0 + .03, u1 - .03, v0 + .03, v1 - .03, .05, .47, "hg_stack")
    f = sv.sides(m, u0, u1, v0, v1, 0)
    for g, a0, a1, ends in ((f[0], -u1, -u0, False), (f[1], u0, u1, False), (f[2], v0, v1, True), (f[3], -v1, -v0, True)):
        w = a1 - a0
        holes = [(a0 + .3, a1 - .3, .85, 2.4)] if g is f[2] else []
        pc.wall(g, a0, a1, .44, top, "hg_teal", holes, thickness=.13)
        for q in holes:
            pc.louvre(g, q, "hg_teal", pitch=.13)
        if not ends:
            for k in range(4):
                x = a0 + .25 + k * (w - .5) / 4
                g.box(x + .03, x + (w - .5) / 4 - .03, -.01, .025, .62, 2.55, "hg_teal")
                g.box(x + .12, x + .17, .02, .06, 1.4, 1.65, "metal_dark")
    c.ubox(m, u0 - .05, 250.85, v0 - .05, v1 + .05, top - .01, top + .09, "hg_teal", "hg_vault_blue")
    c.ubox(m, 250.84, u1 + .05, v0 - .05, v1 + .05, top - .01, top + .03, "hg_teal")
    stack(m, 251.4, -107.2, top + .02, 6.0, .105, .38)


# ------------------------------------------------------------------------------------------------- building behind the gate
def edificio(m):
    """White painted block with a grey band: main body with a thick flat roof and a raised strip over the door, lower wing with the barred window."""
    # main body
    u0, u1, v0, v1 = 261.0, 268.2, -41.2, -36.7
    f = sv.sides(m, u0, u1, v0, v1, 0)
    gate = (-265.7, -263.8, LOW, 2.4)
    two(f[0], -u1, -263.45, 1.15, 3.02, [gate])
    two(f[1], u0, u1, 1.15, 3.02)
    two(f[2], v0, v1, 1.15, 3.02)
    win, d, o = (37.7, 38.6, 1.05, 2.15), (39.35, 40.1, LOW, 2.1), (40.25, 41.0, LOW, 2.2)
    two(f[3], -v1, -v0, 1.15, 3.02, [win, d, o])
    f[0].box(gate[0], gate[1], -1.30, -1.24, 0, 2.4, "void")                      # dark hall behind the open door
    f[0].box(gate[0], gate[0] + .05, -1.25, -.15, 0, 2.4, "hg_wall")
    f[0].box(gate[1] - .05, gate[1], -1.25, -.15, 0, 2.4, "hg_wall")
    f[0].box(gate[0], gate[1], -1.25, -.15, 2.40, 2.45, "soffit")
    f[0].box(gate[0], gate[1], -1.25, .0, -.2, .03, "floor_tile")
    pc.window(f[3], win, 1, ())
    f[3].box(win[0] - .05, win[1] + .05, .0, .05, win[2] - .55, win[2] - .05, "hg_pale_blue")
    pc.door(f[3], d[0], d[1], 2.1, 1, "hg_pale_blue")
    pc.door(f[3], o[0], o[1], 2.2, 1, "metal_dark", glass="glass_dark")
    plate(m, rect(260.2, 268.8, -42.4, -36.2), 3.0, 3.38, "hg_fascia", "hg_deck")
    c.ubox(m, 261.3, 266.9, -41.6, -40.5, 3.37, 4.21, "hg_fascia")
    plate(m, rect(260.95, 267.3, -42.05, -40.1), 4.19, 4.31, "hg_fascia", "hg_deck")
    # lower wing towards the forecourt
    a0, a1, b0, b1 = 260.0, 263.5, -46.2, -41.2
    f = sv.sides(m, a0, a1, b0, b1, 0)
    w = (-262.2, -260.4, 1.45, 2.4)
    two(f[0], -a1, -a0, 1.1, 2.78, [w])
    two(f[2], b0, b1, 1.1, 2.78)
    doors = [(43.7, 44.6, LOW, 2.12), (45.1, 46.0, LOW, 2.12)]
    two(f[3], -b1, -b0, 1.1, 2.78, doors)
    pc.window(f[0], w, 2, ())
    for i in range(12):                                                         # bars
        x = w[0] + .08 + i * (w[1] - w[0] - .16) / 11
        f[0].box(x - .012, x + .012, .02, .045, w[2] - .04, w[3] + .04, "metal_dark")
    for z in (w[2] + .02, w[3] - .04):
        f[0].box(w[0] - .03, w[1] + .03, .015, .05, z, z + .03, "metal_dark")
    for q in doors:
        pc.door(f[3], q[0], q[1], 2.12, 1, "metal_grey")
        f[3].box(q[0] + .10, q[1] - .10, -.09, .0, 1.45, 2.0, "hg_turquoise")
    plate(m, rect(a0 - .2, a1 + .3, b0 - .3, -42.35), 2.76, 2.96, "hg_fascia", "hg_deck")
    c.ubox(m, a0 + .2, 268.0, b0 + .2, v1 - .2, -.5, .02, "concrete_old", "concrete_light")
    # concrete forecourt and brick planters
    c.uprism(m, [(263.5, -50.6), (270.6, -50.6), (270.6, -47.4), (268.9, -41.25), (263.5, -41.25)], -2.6, .05, "concrete_old", "concrete_light")      # its corner stands over the cut of the road: down to the ground
    for a, b, p, q in ((269.0, 269.5, -39.6, -36.9), (269.0, 269.5, -45.6, -42.9)):
        c.ubox(m, a, b, p, q, -.6, .45, "hg_brick_paint", "soil")


def casa(m):
    """White house on top of the cut: grey band up to the sills, three wide windows to the road, dark flat roof with a rim; lower pale roof behind."""
    A, d, n = (281.8, -25.5), (.512, .859), (-.859, .512)
    at = lambda s, w: (A[0] + d[0] * s + n[0] * w, A[1] + d[1] * s + n[1] * w)
    L, W, X, foot = 6.6, 4.65, 7.55, -1.9
    road = pc.facade(m, c.F(*at(L, 0)), c.F(*at(0, 0)))
    north = pc.facade(m, c.F(*at(0, 0)), c.F(*at(0, W)))
    south = pc.facade(m, c.F(*at(L, W)), c.F(*at(L, 0)))
    wins = [(L - b, L - a, 1.27, 2.45) for a, b in ((.55, 1.97), (2.85, 4.27), (5.0, 6.35))]
    two(road, 0, L, 1.27, 3.28, wins, foot, "hg_dado", "hg_wall")
    for w in wins:
        pc.window(road, w, 1, (), frame="metal_dark", sill=None)
    road.box(L - 2.47, L - 2.33, -.02, .10, foot, 3.2, "hg_dado")                # rain pipe boxed between two windows
    one = (3.1, 4.3, 1.27, 2.45)
    two(north, 0, W, 1.27, 3.28, [one], foot, "hg_dado", "hg_wall")
    pc.window(north, one, 1, (), frame="metal_dark", sill=None)
    two(south, 0, W, 1.27, 3.28, [], foot, "hg_dado", "hg_wall")
    back = pc.facade(m, c.F(*at(0, W)), c.F(*at(L, W)))
    pc.wall(back, 0, L, 2.6, 3.28, "hg_wall", thickness=.16)
    pc.parapet_roof(m, geom.ccw([c.F(*at(*q)) for q in ((0, 0), (L, 0), (L, W), (0, W))]), 3.26, 3.55, "hg_wall", "hg_deck_dark", "soffit", "hg_cream_edge", width=.16, sunk=.14)
    # lower part behind
    s0, s1 = .15, L - .15
    north = pc.facade(m, c.F(*at(s0, W - .02)), c.F(*at(s0, X)))
    west = pc.facade(m, c.F(*at(s0, X)), c.F(*at(s1, X)))
    south = pc.facade(m, c.F(*at(s1, X)), c.F(*at(s1, W - .02)))
    door = (.9, 1.8, foot, 2.1)
    two(north, 0, north.length, 1.27, 2.70, [], foot, "hg_dado", "hg_wall")
    two(west, 0, west.length, 1.27, 2.70, [door], foot, "hg_dado", "hg_wall")
    pc.door(west, door[0], door[1], 2.1, 1, "metal_grey")
    two(south, 0, south.length, 1.27, 2.70, [], foot, "hg_dado", "hg_wall")
    m.prism(geom.ccw([c.F(*at(*q)) for q in ((s0 - .2, W + .0), (s1 + .2, W + .0), (s1 + .2, X + .25), (s0 - .2, X + .25))]), 2.68, 2.84, "hg_wall", "hg_white", bottom=True)
    m.prism(geom.ccw([c.F(*at(*q)) for q in ((.17, .17), (L - .17, .17), (L - .17, X - .2), (.17, X - .2))]), -1.9, .03, "concrete_old", "floor_tile")


# ------------------------------------------------------------------------------------------------------- cargo building
def carga(m):
    """Low white building beside the access road: pale green roof with the ridge along it, overhanging eaves, two condensers and a dish on the road side.
    (The first plan had taken its roof for a football pitch.)"""
    u0, u1, v0, v1 = 237.4, 259.9, -76.9, -66.9
    top = lambda v: 3.58 - .088 * abs(v + 71.95)
    f = sv.sides(m, u0, u1, v0, v1, 0)
    slot = [(67.3, 68.7, 2.0, 2.65), (69.0, 69.9, 2.0, 2.65)]
    pc.wall(f[0], -u1, -u0, LOW, 2.98, "hg_panel", thickness=.16)
    pc.wall(f[1], u0, u1, LOW, 2.98, "hg_panel", thickness=.16)
    pc.wall(f[2], v0, v1, LOW, 2.98, "hg_panel", thickness=.16)
    pc.wall(f[3], -v1, -v0, LOW, 2.98, "hg_panel", slot, thickness=.16)
    for q in slot:
        pc.window(f[3], q, 2, (), sill=None)
    r = c.apron(m, 0, 0)
    for a0, a1 in ((u0 + .005, u0 + .15), (u1 - .15, u1 - .005)):                # gables
        r.extrude([(v0 + .01, 2.96), (v1 - .01, 2.96), (v1 - .01, top(v1) - .10), (-71.95, 3.48), (v0 + .01, top(v0) - .10)], a0, a1, "hg_panel")
    for a in (66.9, 70.3, 71.55, 74.0, 76.45):                                   # joints of the panels
        f[3].box(a - .02, a + .02, -.01, .012, .05, 3.0, "hg_wall_worn")
    e0, e1 = -78.25, -66.05
    pc.roof_sheet(r, u0 - .30, u1 + .42, [(e0, top(e0) - .02), (-71.95, 3.56), (e1, top(e1) - .02)], .06, "hg_pale_green", "hg_under_light", "hg_wall", True, .50)
    for s, e in ((-1, e0), (1, e1)):                                            # boxed eaves
        r.box(u0 - .30, u1 + .42, min(e, e - s * .05), max(e, e - s * .05), top(e) - .24, top(e) - .06, "hg_wall")
    for a in (70.15, 72.75):                                                     # condensers on brackets
        c.split(f[3], a, 2.36, .92, .62, .32)
    f[3].box(71.05, 72.8, -.005, .03, 2.44, 2.47, "metal_grey")
    f[3].box(73.6, 76.6, -.005, .03, 2.16, 2.19, "metal_grey")
    # dish at the corner of the eaves
    c.utube(m, (260.0, -77.9, -.8), (260.0, -77.9, 4.0), .05, "hg_galv", 8)
    p = c.F(260.05, -77.9)
    n = c.F(261.05, -78.5)
    k = math.hypot(n[0] - p[0], n[1] - p[1])
    x, y = (n[0] - p[0]) / k, (n[1] - p[1]) / k
    m.tube((p[0], p[1], 3.95), (p[0] + x * .16, p[1] + y * .16, 4.02), .04, "hg_galv", 6)
    m.tube((p[0] + x * .14, p[1] + y * .14, 4.0), (p[0] + x * .32, p[1] + y * .32, 4.12), .12, "light_grey", 20, .55)
    m.tube((p[0] + x * .32, p[1] + y * .32, 4.12), (p[0] + x * .75, p[1] + y * .75, 4.40), .012, "metal_dark", 5)
    m.tube((p[0] + x * .72, p[1] + y * .72, 4.38), (p[0] + x * .80, p[1] + y * .80, 4.43), .045, "metal_dark", 8)


# -------------------------------------------------------------------------------------------------------------- gate A1
def porton(m):
    """Gate A1 on the access lane, measured on the Street View picture of August 2023 with its camera solved on kerbs of the satellite: sliding leaf of 6.7 m, brick wall with the number, fence with green
    cloth in front of the cargo building, green wall to the forecourt, railing of the ramp and the pedestrian portal."""
    u = 260.4
    f = c.east(m, u, 0)                                                         # a = -v
    # leaf: upright ribbed sheet on a frame, between its post and the brick wall
    a0, a1, zt = 55.25, 61.95, 1.80
    f.box(a0 - .09, a0 + .09, -.09, .09, LOW, zt + .17, "hg_gate")
    f.box(a1 - .07, a1 + .03, -.09, .03, LOW, zt + .10, "hg_gate")
    f.box(a0 - .34, a0 - .06, -.05, .05, zt + .10, zt + .16, "hg_gate")          # guide with its two rollers on the post
    for x in (a0 - .31, a0 + .02):
        f.box(x - .035, x + .035, -.05, .05, zt - .05, zt + .44, "hg_gate")
    f.box(a0 + .09, a1 - .07, -.02, .02, .07, zt - .03, "hg_gate")
    for z in (.07, zt - .09):
        f.box(a0 + .09, a1 - .07, -.05, .05, z, z + .08, "hg_gate")
    n = 34
    for i in range(n):
        x = a0 + .2 + (a1 - a0 - .4) * i / (n - 1)
        f.box(x - .035, x + .035, .015, .045, .14, zt - .08, "hg_gate")
    f.box(a0 - .1, a1 + .1, -.06, .06, -.2, .035, "metal_dark")                   # track
    for x in (a0 + .8, a1 - .8):
        f.tube((x, -.03, .08), (x, .03, .08), .06, "metal_dark", 10)
    for x in (a0 + .55, a0 + 1.25, a0 + 4.7):                                    # short ends of the frame above the sheet
        f.box(x - .025, x + .025, -.03, .03, zt - .05, zt + .22, "hg_gate")
    s = (58.19, 58.99, 1.10, 1.71)
    f.box(s[0], s[1], .04, .058, s[2], s[3], "hg_sign")
    f.text("PROHIBIDA LA ENTRADA", .056, (s[0] + s[1]) / 2, s[3] - .065, "black", .062, bold=.004)
    f.face([((s[0] + s[1]) / 2 + .215 * math.cos(k * math.pi / 12), .063, s[2] + .265 + .215 * math.sin(k * math.pi / 12)) for k in range(24)], "hg_sign_mark")
    f.box((s[0] + s[1]) / 2 - .15, (s[0] + s[1]) / 2 + .15, .058, .066, s[2] + .235, s[2] + .295, "hg_sign")
    for a, b, z0, z1, mat in ((59.61, 59.88, 1.16, 1.63, "white"), (60.52, 60.99, 1.14, 1.60, "hg_sign"), (61.37, 61.61, 1.21, 1.62, "white")):
        f.box(a, b, .04, .055, z0, z1, mat)
    f.box(59.67, 59.82, .05, .060, 1.36, 1.56, "black")                          # figure and lines of the white sheet, too small to read
    for z in (1.21, 1.26, 1.31):
        f.box(59.65, 59.84, .05, .058, z, z + .015, "black")
    # brick wall with the number of the gate, on the raised pavement, and the wires over it
    b0, b1 = 61.98, 64.55
    f.box(b0, b1, -.13, .13, LOW, 2.05, "hg_brick_small", "concrete_light")
    f.box(b0 - .02, b1 + .02, -.17, .17, 2.04, 2.10, "concrete_light")
    f.box(62.42, 62.84, .12, .145, 1.67, 1.95, "light_grey")
    f.text("A1", .27, 62.63, 1.81, "black", .149, bold=.02)
    for x in (b0 + .06, b1 - .06):
        f.box(x - .025, x + .025, -.025, .025, 2.05, 2.92, "hg_gate_dark")
    for z in (2.35, 2.62, 2.88):
        f.tube((b0 + .06, 0, z), (b1 - .06, 0, z), .006, "metal_grey", 3, caps=False)
    # green cloth on the first two bays of the fence, which starts at the end of the brick wall
    c.ubox(m, 260.745, 260.775, -68.9, -65.0, -.6, 1.55, "hg_gate")
    p, q = c.F(260.42, -64.62), c.F(260.76, -65.02)
    g = pc.facade(m, p, q)
    g.box(-.02, g.length + .02, -.015, .015, -.6, 1.55, "hg_gate")
    # green wall from the gate to the forecourt
    p, q = c.F(u + .02, -55.16), c.F(263.45, -49.75)
    g = pc.facade(m, q, p)
    L = g.length
    g.box(.05, L - .05, -.02, .02, .08, 1.78, "hg_gate")
    k = round(L / .2)
    for i in range(k):
        x = .12 + (L - .24) * i / (k - 1)
        g.box(x - .03, x + .03, .015, .04, .1, 1.76, "hg_gate")
    for x in (.06, L / 2, L - .07):
        g.box(x - .05, x + .05, -.08, -.01, LOW, 1.86, "hg_gate")
    # railing between the ramp and the way behind it
    g = c.east(m, 264.2, 0)
    r0, r1 = 51.7, 55.3
    for x in (r0, (r0 + r1) / 2, r1):
        g.tube((x, 0, LOW), (x, 0, .68), .028, "hg_gate", 8)
    for z in (.24, .67):
        g.tube((r0 - .03, 0, z), (r1 + .03, 0, z), .026, "hg_gate", 8)
    # portal of the forecourt: posts, lattice beam, leaf with its diagonal
    f = c.land(m, -49.2, .05)                                                   # a = -u
    for a in (-270.8, -268.62, -268.42, -265.9, -263.6):
        f.box(a - .05, a + .05, -.05, .05, LOW - 1.5, 3.0, "hg_gate")            # the last one stands on the slope of the road
    for z in (2.74, 2.98):
        f.box(-270.85, -263.55, -.03, .03, z, z + .05, "hg_gate")
    for i in range(25):
        a = -270.6 + 6.85 * i / 24
        f.box(a - .015, a + .015, -.02, .02, 2.77, 3.0, "hg_gate")
    l0, l1 = -268.34, -265.98
    for a in (l0 + .03, l1 - .03):
        f.box(a - .03, a + .03, -.03, .03, .08, 2.12, "hg_gate")
    for z in (.08, 1.08, 2.07):
        f.box(l0 + .03, l1 - .03, -.025, .025, z, z + .05, "hg_gate")
    f.tube((l0 + .05, 0, 2.08), (l1 - .05, 0, .12), .02, "hg_gate", 6)
    for z in (.35, 1.85):                                                        # hinges
        f.box(-268.40, l0 + .03, -.02, .02, z, z + .10, "hg_gate")
    f.box(l0 + .03, l0 + .08, -.02, .02, .1, 2.1, "hg_gate")
    s = [(l0 + .06, 0, .12), (l1 - .06, 0, .12), (l1 - .06, 0, 2.08), (l0 + .06, 0, 2.08)]
    f.sheet(s, "chainlink_green")
    f.sheet([(-270.75, 0, .1), (-268.67, 0, .1), (-268.67, 0, 2.35), (-270.75, 0, 2.35)], "chainlink_green")
    f.box(-270.75, -268.67, -.02, .02, 2.33, 2.37, "hg_gate")
    f.box(-270.75, -268.67, -.02, .02, .08, .12, "hg_gate")


def build(ap, b):
    n = b["name"]
    m = Mesh(n, n)
    {"Caseta_Planta": planta, "Contenedor": contenedor, "Caseta_Azul": azul, "Edificio_Oriental": edificio, "Casa_Oriental": casa, "Edificio_Carga": carga, "Cancha": carga,
     "Porton_A1": porton}[n](m)
    m.done()
