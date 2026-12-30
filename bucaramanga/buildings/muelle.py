"""Pier of SKBG: four white blocks at the boarding bridges, the slatted corridors between them, the hall behind bridges 3 and 4, the link to the terminal and the
diagonal corridor to the square block. Frame (u, v, z) of common.py; heights read against the 3.08 m bands of the floodlight masts in V2 (22 Dec 2026) and V3.

Sources: photo from the tower (Dec 2025), V2, V3, satellite. The inside, the back and the lower level were never seen: plain, and declared in research/evidence.md."""
import math

from aptkit import pieces as pc
from aptkit.mesh import Mesh
from common import *

FL = 4.20                                                                       # floor of the pier; the terminal stays at MAIN and the link corridor is the ramp
BAND = 2.00                                                                     # top of the olive-grey base band
VF, VS = -64.00, -64.30                                                         # front of the white blocks, front of the slats
VB, VD = -68.35, -67.65                                                         # back of the corridors; back of the blocks that leave room for the roof ducts
CAP, SLAT = 7.50, 7.22                                                          # roof and top of the slats
CEIL, DECK = 6.80, 7.42                                                         # ceiling; floor of the roofless yards
DOORS = {1: 23.4, 2: 61.9, 3: 96.4, 4: 146.5}                                   # centres of the doorways of the bridges, 2.40 wide, z 4.20-6.40
#         u0     u1     back    top
NODE = {1: (21.90, 30.30, -68.40, 8.60), 2: (60.35, 68.35, VD, 8.25), 3: (90.72, 98.40, VD, 8.38), 4: (145.20, 152.60, -68.40, 8.50)}
BLOCK = (121.25, 130.86, VD, 8.38)
#           u0     u1     underside, slit bottom, slit top
CORR = {1: (30.30, 60.35, 3.78, 5.58, 5.95), 2: (68.70, 90.47, 3.50, 5.30, 5.93), 3: (98.40, 121.25, 3.50, 5.30, 5.93), 4: (130.86, 144.95, 3.50, 5.30, 5.93)}


# ---------------------------------------------------------------------------------- pieces of the pier
def slats(f, a0, a1, z0, z1, mat="slat_silver", trim=False):
    """Horizontal metal slats. One flat face: `slats` in the `aging` of the material draws them, because on faces of 12 cm there is no room for the dirt that V3 shows. trim: edge that closes the wall from below."""
    f.face([(a0, 0, z0), (a1, 0, z0), (a1, 0, z1), (a0, 0, z1)], mat)
    if trim:
        f.box(a0, a1, -.08, .012, z0 - .015, z0 + .022, mat)


def slat_wall(f, a0, a1, z0, slit, top, mat="slat_silver", posts=(), post=.075):
    """Wall of a corridor: slats, the long narrow window with its sill, and the plain inside."""
    s0, s1 = slit
    slats(f, a0, a1, z0, s0 - .13, mat, trim=True)
    slats(f, a0, a1, s1 + .03, top, mat)
    f.box(a0, a1, -.20, .035, s0 - .13, s0, "panel_white")                      # sill
    f.box(a0, a1, -.20, -.004, s1, s1 + .03, mat)
    f.sheet([(a0, -.185, s0), (a1, -.185, s0), (a1, -.185, s1), (a0, -.185, s1)], "glass_dark")
    for lo, hi in ((z0, s0 - .13), (s1 + .03, top)):                            # inside
        f.face([(a1, -.20, lo), (a0, -.20, lo), (a0, -.20, hi), (a1, -.20, hi)], "interior_wall")
    for a in posts:
        f.box(a - post / 2, a + post / 2, -.175, -.115, s0 - .01, s1 + .01, "panel_white")


def truss(f, a0, a1, z0, z1, slit, first, period, b=-.075, size=.10, posts=()):
    """Warren truss of the corridor (`first` is a low node), drawn only where it crosses the narrow window, in front of the glass."""
    s0, s1 = slit
    k0 = math.floor((a0 - first) / period) - 1
    for k in range(k0, k0 + int((a1 - a0) / period) + 4):
        low = first + k * period
        for top in (low - period / 2, low + period / 2):
            p, q = (low + (top - low) * (z - z0) / (z1 - z0) for z in (s0 - .06, s1 + .02))
            if min(p, q) > a0 + .1 and max(p, q) < a1 - .1:
                f.tube((p, b, s0 - .06), (q, b, s1 + .02), size / 2, "panel_white", 4)
    for a in posts:
        f.box(a - .035, a + .035, b - .035, b + .035, s0 - .06, s1 + .02, "panel_white")


def shell(m, u0, u1, v0, v1, z0, z1, mat, front=(), back=(), west_=(), east_=(), t=.22, inside="interior_wall"):
    """Four walls with holes; the openings are given in u (front, back) or v (west_, east_), whatever the direction of the frame."""
    flip = lambda q: [(-b, -a, c, d) for a, b, c, d in q]
    pc.wall(apron(m, v1), u0, u1, z0, z1, mat, front, t, inside)
    pc.wall(land(m, v0), -u1, -u0, z0, z1, mat, flip(back), t, inside)
    pc.wall(west(m, u0), v0 + t, v1 - t, z0, z1, mat, west_, t, inside)
    pc.wall(east(m, u1), -v1 + t, -v0 - t, z0, z1, mat, flip(east_), t, inside)


def base(m, u0, u1, v0, v1, z1=BAND, mat="band_olive"):
    """Painted base of a closed block: only its skin."""
    apron(m, v1).panel(u0, u1, F0, z1, 0, mat)
    land(m, v0).panel(-u1, -u0, F0, z1, 0, mat)
    west(m, u0).panel(v0, v1, F0, z1, 0, mat)
    east(m, u1).panel(-v1, -v0, F0, z1, 0, mat)


def coping(m, u0, u1, v0, v1, z, w=.24, out=.03, mat="panel_white"):
    o = [(u0 - out, v0 - out), (u1 + out, v0 - out), (u1 + out, v1 + out), (u0 - out, v1 + out)]
    i = [(u0 + w, v0 + w), (u1 - w, v0 + w), (u1 - w, v1 - w), (u0 + w, v1 - w)]
    uprism(m, o, z - .015, z + .05, mat, bottom=True, holes=[i])


def rail_yard(m, u0, u1, v0, v1, z0, z1, mat="panel_white"):
    """White pipe frame round the equipment of a roof."""
    q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        for z in (z1, z0 + (z1 - z0) * .55):
            utube(m, (a, b, z), (c, d, z), .028, mat, 6)
        n = max(1, round(math.dist((a, b), (c, d)) / 1.4))
        for i in range(n):
            x, y = a + (c - a) * i / n, b + (d - b) * i / n
            utube(m, (x, y, z0 - .03), (x, y, z1), .028, mat, 6)


def column_white(m, u, v, top, plinth=1.35):
    """White concrete column of the lane: plinth, shaft and widened head."""
    ubox(m, u - .30, u + .30, v - .30, v + .30, F0, plinth, "concrete_light")
    ubox(m, u - .175, u + .175, v - .175, v + .175, plinth - .01, top - .29, "wall_white")
    f = apron(m, 0)
    for z, k in ((top - .30, .215), (top - .215, .255), (top - .13, .285)):
        f.box(u - k, u + k, v - k, v + k, z, z + .13 if k > .28 else z + .09, "wall_white")


# ---------------------------------------------------------------------------------- the four blocks at the bridges
def nodes(ap, b):
    m, g, k = Mesh("Muelle_bloques", b["name"]), Mesh("Muelle_interior", b["name"]), Mesh("Muelle_equipos", b["name"])
    gate = lambda i: (DOORS[i] - 1.20, DOORS[i] + 1.20, FL - .008, 6.40)    # the floor of the bridge enters 6 cm over the sill
    hole, small = (-67.95, -64.75, FL, 6.70), (-67.35, -64.75, FL, 6.70)        # passages between a block and the corridor beside it

    def room_and_roof(u0, u1, v0, top, end=None):
        coping(m, u0, end or u1, v0, VF, top)
        ubox(g, u0 + .20, u1 - .20, v0 + .20, VF - .20, FL - .25, FL, "concrete", "terrazzo")
        ubox(m, u0 + .20, u1 - .20, v0 + .20, VF - .20, DECK - .30, DECK, "concrete", "roof_membrane")
        pc.ceiling(apron(g, 0), u0 + .20, u1 - .20, v0 + .20, VF - .20, CEIL)
    for i, (u0, u1, v0, top) in NODE.items():
        front = [gate(i)] + ([(93.30, 94.20, FL, FL + 2.06)] if i == 3 else [])
        back = [(64.45, 66.85, FL, 6.40)] if i == 2 else []
        side = small if i in (2, 3) else hole
        base(m, u0, u1, v0, VF)
        shell(m, u0, u1, v0, VF, BAND, top, "wall_white", front, back, [] if i == 1 else [side], [] if i == 4 else [side])
        room_and_roof(u0, u1, v0, top)
    for u0, u1 in ((68.33, 68.70), (90.47, 90.74), (144.95, 145.22)):           # white returns beside blocks 2, 3 and 4: posts, lintel and threshold
        ubox(m, u0, u1, VS - .20, VS + .12, F0, CAP + .02, "wall_white")
        ubox(m, u0, u1, VB + .02, VB + .34, F0, CAP + .02, "wall_white")
        ubox(m, u0, u1, VB + .30, VS - .18, 6.70, CAP + .02, "wall_white")
        ubox(m, u0, u1, VB + .30, VS - .18, 3.52, FL, "wall_white", "terrazzo")
    ubox(m, 120.86, 121.27, VS - .24, VS + .12, F0, 3.52, "wall_white")

    # the plain white block between corridors 3 and 4, with its parapet over corridor 4
    u0, u1, v0, top = BLOCK
    base(m, u0, u1, v0, VF)
    shell(m, u0, u1, v0, VF, BAND, top, "wall_white", (), (), [small], [small])
    ubox(m, u1 - .01, 133.60, v0, VF, 6.65, top - .005, "wall_white")
    room_and_roof(u0, u1, v0, top, 133.60)

    # door beside bridge 3, dark blue with two vision panels
    f = apron(m, VF, FL)
    pc.door(f, 93.30, 94.20, 2.06, 1, "door_navy", "panel_white", None, .10)
    for z0, z1 in ((1.18, 1.72), (.52, .92)):
        f.box(93.53, 93.97, -.10, -.078, z0, z1, "glass_black")
    # door of block 1 under corridor 1, and its lamp
    f = east(m, NODE[1][1])
    f.box(65.55, 66.65, -.01, .05, F0, 2.16, "metal_grey")
    f.box(65.62, 66.58, .03, .065, .03, 2.09, "metal_dark")
    pc.wall_light(f, 65.05, 3.30, "lamp_white")

    # ---- equipment of the roofless yards
    A, z = apron(k, 0), DECK - .01
    for u0, u1, v0, v1, z1 in ((23.75, 25.15, -66.10, -64.95, 8.42), (25.75, 27.35, -66.55, -65.35, 8.50)):               # block 1: two white boxes on the line of the duct
        ubox(k, u0, u1, v0, v1, z, z1, "panel_white")
        ubox(k, u0 + .12, u1 - .12, v1 - .01, v1 + .02, DECK + .18, z1 - .16, "grille")
    ubox(k, 25.10, 25.80, -66.00, -65.45, DECK + .25, 8.20, "duct_silver")
    ubox(k, 27.30, 28.05, -66.30, -65.60, DECK + .28, 8.22, "duct_silver")
    rail_yard(k, 22.95, 28.60, -64.95 + .10, -64.42, DECK, 8.75)
    for p, q in (((28.0, -65.95), (29.2, -66.2)), ((27.75, -67.6), (29.2, -66.75)), ((28.1, -64.75), (29.2, -65.85))):   # three branches that join
        bar(k, (*F(*p), 8.02), (*F(*q), 8.02), .46, .30, "duct_silver")
        if p[1] != -65.95:
            ubox(k, p[0] - .20, p[0] + .10, p[1] - .16, p[1] + .16, z, 8.10, "duct_silver")
    ubox(k, 28.95, 29.75, -67.15, -65.55, 7.70, 8.32, "duct_silver")
    ubox(k, 29.40, 29.80, -66.52, -66.10, 8.10, 8.90, "duct_silver")
    ubox(k, 29.70, 30.72, -66.52, -66.10, 8.62, 8.90, "duct_silver")            # over the parapet and down to the roof of corridor 1
    ubox(k, 30.42, 30.72, -66.52, -66.10, 7.45, 8.70, "duct_silver")
    pc.ac_unit(A, 62.2, -67.0, z, 2.35, 1.45, .92, 2, "panel_white")            # block 2
    rail_yard(k, 60.75, 67.95, -67.25, -64.45, DECK, 8.98)
    for v in (-65.6, -66.0):
        utube(k, (65.2, v, 7.67), (67.9, v, 7.67), .09, "duct_silver", 8)
    for u in (65.4, 66.6, 67.7):
        ubox(k, u - .05, u + .05, -66.15, -65.45, z, 7.60, "metal_grey")
    pc.ac_unit(A, 91.5, -66.9, z, 1.10, .80, .80, 1, "panel_white")             # block 3
    ubox(k, 92.9, 93.5, -65.6, -65.0, z, DECK + .55, "panel_white")
    ubox(k, 94.45, 98.20, -67.45, -64.21, z, 7.62, "void")                      # dark shaft with a louvre on its far side
    ubox(k, 94.30, 94.48, -67.46, -64.20, z, 8.10, "wall_white")
    pc.louvre(west(k, 98.08), (-67.40, -65.70, 7.61, 8.30), "metal_grey", .06, .11)
    for u, w, d, h in ((122.0, 1.5, 1.0, 1.05), (124.0, 1.5, 1.0, 1.05), (126.6, 2.1, 1.3, 1.25)):                      # white block
        pc.ac_unit(A, u, -67.0, z, w, d, h, 2, "panel_white")
    pc.duct(A, [(122.7, -65.3, 7.85), (129.6, -65.3, 7.85), (129.6, -67.3, 7.85)], .17, "duct_silver", z)
    pc.ac_unit(A, 147.6, -67.4, z, 2.3, 1.4, .95, 2, "panel_white")             # block 4
    pc.duct(A, [(146.0, -65.4, 7.80), (150.9, -65.4, 7.80), (150.9, -67.6, 7.80)], .15, "duct_silver", z)
    for q in (m, g, k):
        q.done(30)


# ---------------------------------------------------------------------------------- the four corridors
def corridors(ap, b):
    m, g, r = Mesh("Muelle_corredores", b["name"]), Mesh("Muelle_corredores_int", b["name"]), Mesh("Muelle_techos", b["name"])
    posts = {1: [44.55 + 2.15 * k for k in range(-6, 8)], 2: [68.90 + .985 * k for k in range(22)], 3: [98.70 + .99 * k for k in range(23)], 4: [131.76 + 1.015 * k for k in range(13)]}
    beams = {1: (46.70, 4.30), 2: (71.45, 5.53), 3: (118.55, 6.00), 4: (134.45, 6.90)}                                  # low node of the truss, period
    for i, (u0, u1, under, s0, s1) in CORR.items():
        a0, a1 = u0 - .02, u1 + .02
        f, h = apron(m, VS), land(m, VB)
        slat_wall(f, a0, a1, under, (s0, s1), SLAT, posts=posts[i] if i > 1 else ())
        truss(f, a0, a1, FL - .02, CEIL + .02, (s0, s1), *beams[i], posts=posts[i] if i == 1 else ())
        if i == 1:                                                              # its back looks at the lane: the same slats
            slat_wall(h, -57.55, -a0, under, (s0, s1), SLAT)
            pc.wall(h, -a1, -57.55, under, SLAT, "wall_white", (), .20, "interior_wall")
        else:
            pc.wall(h, -a1, -a0, under, SLAT, "wall_white", [(-112.60, -110.00, FL, 6.70)] if i == 3 else (), .20, "interior_wall")   # 3 opens to the hall
        ubox(m, a0, a1, VB + .035, VS - .035, under + .004, FL, "soffit_metal", "terrazzo")
        pc.ceiling(apron(g, 0), a0, a1, VB + .19, VS - .19, CEIL)
        if i == 1:
            ubox(r, a0, a1, VB - .05, VS + .05, SLAT - .02, 7.40, "slat_silver", "roof_cream")
            pc.roof_sheet(apron(r, 0), 31.95, 57.90, [(-68.52, 7.47), (-64.18, 7.47)], .085, "roof_cream", "roof_cream", "panel_white", True, .50)
        else:
            ubox(r, a0, a1, -68.90, VS + .07, SLAT - .02, CAP, "panel_white", "roof_cream")
    for u0, u1 in ((60.33, 68.72), (90.45, 98.42), (121.23, 130.88), (144.93, 145.24)):                                 # the same roof behind the blocks, under the ducts
        ubox(r, u0, u1, -68.90, VD + .01, SLAT - .02, CAP - .002, "panel_white", "roof_cream")
    # flat duct along the roof of corridor 1, round the corner of block 2, and the two silver ducts as far as the end of the hall
    ubox(r, 30.45, 57.95, -66.50, -66.12, 7.50, 7.72, "duct_silver")
    for u in (33.0, 37.1, 41.2, 45.3, 49.4, 53.5):
        ubox(r, u - .05, u + .05, -66.60, -66.02, 7.44, 7.52, "metal_grey")
        ubox(r, u + 1.95, u + 2.02, -66.52, -66.10, 7.48, 7.74, "metal_grey")   # joints of the sheet metal
    ubox(r, 57.55, 57.95, -68.72, -66.11, 7.44, 7.73, "duct_silver")
    ubox(r, 57.46, 60.90, -68.74, -67.76, 7.39, 8.20, "duct_silver")
    A = apron(r, 0)
    pc.duct(A, [(60.7, -68.46, 7.98), (91.9, -68.46, 7.98), (92.3, -68.46, 8.36), (133.7, -68.46, 8.36)], .27, "duct_silver")
    pc.duct(A, [(60.7, -67.98, 7.92), (91.9, -67.98, 7.92), (92.3, -67.98, 8.30), (133.7, -67.98, 8.30)], .20, "duct_silver")
    for u in [62.5 + 4.2 * k for k in range(17)]:
        ubox(r, u - .04, u + .04, -68.74, -67.78, CAP - .02, (7.98 if u < 92 else 8.36) - .16, "metal_grey")
    ubox(r, 133.4, 135.9, -68.88, -67.72, CAP - .02, 8.32, "panel_white")                                               # box unit where they end, hidden behind the parapet from the apron (V3)
    pc.louvre(apron(r, -67.71), (133.7, 135.6, 7.62, 8.18), "louvre_grey", .05, .10)
    ubox(r, 98.9, 120.9, -65.32, -65.10, CAP - .01, CAP + .012, "void")                                                 # long dark slot of the roof of corridor 3
    ubox(r, 98.9, 120.9, -65.10, -65.04, CAP - .01, CAP + .10, "panel_white")
    ubox(m, 73.60, 90.46, -65.05, -64.42, 3.22, 3.515, "panel_white")                                                   # light steel edge under corridor 2
    for q in (m, g, r):
        q.done(30)


# ---------------------------------------------------------------------------------- strip behind corridor 2, hall, equipment deck, link and diagonal corridor
def behind(ap, b):
    m, g, k = Mesh("Muelle_atras", b["name"]), Mesh("Muelle_sala", b["name"]), Mesh("Muelle_atras_equipos", b["name"])
    # low strip behind corridor 2: blank pale west end, cream ribbed roof, brown fascia towards the terminal
    W, E, N = 57.50, 91.32, -71.35                                              # its edge hangs just behind the kerb of the service road (photo from the tower)
    zs, zr = 3.90, 7.78
    west(m, W).panel(N, VB + .02, zs, zr - .19, 0, "wall_pale")
    f = land(m, N)
    f.panel(-64.02, -W, zs, zr - .19, 0, "wall_white")
    f.panel(-E, -67.28, zs, zr - .19, 0, "wall_white")
    m.flat(FF((W, N), (E, N), (E, VB + .02), (W, VB + .02)), zs, "soffit", up=False)
    m.flat(FF((60.30, VB + .02), (68.75, VB + .02), (68.75, VD + .04), (60.30, VD + .04)), zs, "soffit", up=False)
    pc.roof_sheet(apron(m, 0), W - .12, E + .02, [(N - .15, zr), (-68.86, zr)], .20, "roof_cream", "soffit_metal", "fascia_brown", True, .50)
    ubox(m, 57.95, E + .01, -68.93, -68.87, CAP - .04, zr - .17, "fascia_brown")
    column_white(m, 57.90, -71.10, zs + .02)
    for u0, u1 in ((90.44, 98.43), (121.22, 130.89)):                           # floor of the joint between the hall and blocks 3 and centre
        ubox(m, u0, u1, -68.93, VD + .02, 3.30, FL - .3, "soffit")
    # link to the terminal: dark cladding, one narrow slit; its floor is the ramp from 3.60 to 4.20
    u0, u1, v0, v1, lo, hi = 64.00, 67.30, -76.66, -67.60, 3.05, 8.10
    slit = (5.45, 6.02)
    for f, a0, a1 in ((west(m, u0), v0, N + .02), (east(m, u1), -N - .02, -v0)):
        slats(f, a0, a1, lo, slit[0], "slat_dark", trim=True)
        slats(f, a0, a1, slit[1], hi - .16, "slat_dark")
        f.box(a0, a1, -.16, .02, slit[0] - .05, slit[0], "panel_white")
        f.box(a0, a1, -.16, -.004, slit[1], slit[1] + .05, "slat_dark")
        f.sheet([(a0, -.10, slit[0]), (a1, -.10, slit[0]), (a1, -.10, slit[1]), (a0, -.10, slit[1])], "glass_dark")
    for f, a0, a1, c0, c1 in ((west(g, u1 - .15), v0 + .05, v1, N, v1), (east(g, u0 + .15), -v1, -v0 - .05, -v1, -N)):  # inside: two walls, open at the slits
        f.panel(a0, a1, 3.40, slit[0], 0, "interior_wall")
        f.panel(a0, a1, slit[1], 6.62, 0, "interior_wall")
        f.panel(c0, c1, slit[0], slit[1], 0, "interior_wall")
    f = land(g, 0)
    a0, a1 = -u1 + .14, -u0 - .14
    open_end(f, [(67.62, FL), (67.62, FL - .30), (76.599, MAIN - .30), (76.599, MAIN), (68.05, FL)], 76.599, a0, a1, "concrete", "terrazzo")       # its end touches the floor of the terminal
    pc.ceiling(apron(g, 0), u0 + .14, u1 - .14, v0 + .04, v1, 6.60)
    ubox(m, u0 - .06, u1 + .06, v0, -68.95, hi - .18, hi, "panel_white", "roof_cream")
    ubox(m, u0 + .035, u1 - .035, v0, N + .02, lo + .003, lo + .12, "soffit_metal")
    ubox(m, u0 + .04, u1 - .04, N - .02, v1 + .04, 3.36, zs + .015, "panel_white", "soffit")                               # floor of the neck where it hangs under the strip
    # hall behind bridges 3 and 4: floor 3.60 like the terminal, cream roof higher than the corridors
    u0, u1, v0, v1, lo, hi = 91.30, 131.00, -76.66, -68.90, 3.10, 8.95
    west(m, u0).panel(v0, v1, lo, hi - .55, 0, "wall_pale")
    east(m, u1).panel(-v1, -v0, lo, hi - .55, 0, "wall_white")
    apron(m, v1).panel(u0, u1, CAP - .05, hi - .55, 0, "metal_dark")                                                    # low dark band over the corridors
    ubox(m, u0 - .10, u1 + .10, v0 + .02, v1 + .12, hi - .56, hi, "panel_white", "roof_cream")
    ubox(m, u0 + .01, u1 - .01, -76.599, v1 - .01, lo, MAIN, "soffit", "terrazzo")                                       # it touches the floor of the terminal
    for u in (93.7, 99.7, 105.8, 112.4, 118.5, 125.0, 129.6):                                                           # small vents of the satellite picture
        utube(k, (u, -70.9, hi - .02), (u, -70.9, hi + .24), .13, "metal_grey", 10)
        utube(k, (u, -70.9, hi + .23), (u, -70.9, hi + .30), .19, "metal_dark", 10)
    vi = v1 - .10                                                               # inside of the hall
    pc.wall(land(g, vi), -u1 + .15, -u0 - .15, MAIN - .02, 7.02, "interior_wall", [(-112.60, -110.00, FL, 6.70)], .12, "interior_wall")
    east(g, u0 + .15).panel(-vi, -v0 - .04, MAIN - .02, 7.02, 0, "interior_wall")
    west(g, u1 - .15).panel(v0 + .04, vi, MAIN - .02, 7.02, 0, "interior_wall")
    A = apron(g, 0)
    pc.ceiling(A, u0 + .14, u1 - .14, v0 + .04, vi + .02, 7.00)
    vb = vi - 1.75                                                              # slope along u, (102.8, 3.60) to (110.0, 4.20), and landing at the passage
    ubox(g, 110.00, 112.60, vb, vi + .01, MAIN - .02, FL, "concrete", "terrazzo")
    A.face([(102.8, vi, MAIN + .003), (110.01, vi, FL), (110.01, vb, FL), (102.8, vb, MAIN + .003)], "terrazzo")
    land(g, vb).face([(-110.01, 0, MAIN - .01), (-102.8, 0, MAIN - .01), (-110.01, 0, FL)], "concrete")
    pc.railing(A, [(102.9, vb + .05, MAIN), (110.0, vb + .05, FL), (112.55, vb + .05, FL), (112.55, vi - .05, FL)], 0, 1.0, "steel", 1.5, (.5,))
    ubox(m, 109.98, 112.62, vi - .02, VB + .02, FL - .20, FL + .002, "concrete", "terrazzo")                            # threshold between hall and corridor
    for x in (109.95, 112.65):
        ubox(m, x - .06, x + .06, vi - .02, VB + .02, FL - .02, 6.80, "interior_wall")
    ubox(m, 109.90, 112.70, vi - .02, VB + .02, 6.70, 6.82, "interior_wall")
    for u in (94.6, 116.2, 124.0):                                              # seats, plain
        pc.seats(land(g, -71.6, MAIN), -u - 4.8, 0, 8, "seat", True)
    # equipment deck between the hall and block 4; the diagonal corridor trims it
    lo, hi = 3.50, 7.20
    uprism(m, [(131.02, VB + .02), (145.62, VB + .02), (150.50, -72.82), (150.50, -76.66), (131.02, -76.66)], lo, hi, "wall_white", "roof_membrane", bottom=True)
    ubox(k, 144.55, 147.05, -73.95, -71.20, hi - .02, hi + .05, "void")                                                 # dark opening with its kerb
    for x0, x1, y0, y1 in ((144.40, 147.20, -74.10, -73.93), (144.40, 147.20, -71.22, -71.05), (144.40, 144.57, -73.94, -71.21), (147.03, 147.20, -73.94, -71.21)):
        ubox(k, x0, x1, y0, y1, hi - .02, hi + .42, "wall_white")
    # big white cooling unit beside the diagonal corridor, over the road that comes out from under the building: plan from the satellite (four fans on its long side), height from the
    # photo of the tower, silver elbow from V3. The steel beams that carry it from the deck to the square block are supposed
    x = pc.Frame(k, F(154.4, -77.36), (F(.738, -.675)[0] - F(0, 0)[0], F(.738, -.675)[1] - F(0, 0)[1]))                  # a along the corridor towards the square block, b towards the corridor
    for b0 in (-1.25, 1.05):
        x.box(-5.6, 6.9, b0, b0 + .20, 6.88, 7.18, "metal_grey")
    for a in (-2.45, -.8, .8, 2.35):
        x.box(a, a + .12, -1.10, 1.10, 6.96, 7.16, "metal_grey")
    x.box(-2.5, 2.5, -1.45, 1.45, 7.17, 10.10, "panel_white")
    for a in (-1.25, 0, 1.25):
        x.box(a - .02, a + .02, 1.44, 1.462, 7.25, 10.02, "metal_grey")
        x.box(a - .02, a + .02, -1.462, -1.44, 7.25, 10.02, "metal_grey")
    for a in (-1.88, -.63, .63, 1.88):
        x.tube((a, -1.08, 10.08), (a, -1.08, 10.24), .30, "metal_dark", 14)
    x.box(-1.9, 1.9, -1.475, -1.44, 7.60, 8.70, "grille")
    pc.duct(x, [(-2.45, .10, 9.05), (-3.25, .10, 9.05), (-3.55, .10, 8.65), (-3.55, .10, 7.78), (-4.6, .10, 7.60), (-6.1, .10, 7.60)], .34, "duct_silver")
    x.tube((-6.1, .10, 7.60), (-6.1, .10, 7.17), .34, "duct_silver", 16)
    A = apron(k, 0)
    for u, v, w, d, h in ((132.0, -74.6, 1.9, 1.2, 1.35), (134.7, -74.6, 1.9, 1.2, 1.35), (137.6, -74.7, 2.4, 1.4, 1.5), (141.2, -74.6, 1.9, 1.2, 1.35), (133.0, -71.6, 1.4, .9, 1.0), (138.0, -71.6, 1.4, .9, 1.0)):
        pc.ac_unit(A, u, v, hi - .01, w, d, h, 2, "panel_white")
    rail_yard(k, 131.5, 143.6, -75.2, -70.0, hi, hi + 1.05)
    pc.duct(A, [(133.7, -70.4, 7.55), (142.9, -70.4, 7.55), (142.9, -73.5, 7.55)], .16, "duct_silver", hi - .01)
    # diagonal corridor from block 4 to the square block: closed, ribbed roof; it ends 6 cm inside the wall of the square block, square to it
    p, q = (146.95, -68.28), (160.565, -80.735)
    n = math.dist(p, q)
    d = ((q[0] - p[0]) / n, (q[1] - p[1]) / n)
    side = lambda k: (p[0] - d[1] * k + d[0] * (-68.35 - p[1] - d[0] * k) / d[1], -68.35)                               # where each side line meets the back of block 4
    end = lambda k: (q[0] - d[1] * k, q[1] + d[0] * k)
    uprism(m, [side(1.0), side(-1.0), end(-1.0), end(1.0)], 3.95, 6.95, "wall_white", bottom=True)
    f = pc.Frame(m, F(*q), (F(*p)[0] - F(*q)[0], F(*p)[1] - F(*q)[1]))
    pc.roof_sheet(f, .07, n + 1.1, [(-1.12, 7.06), (1.12, 7.06)], .14, "roof_cream", "soffit_metal", "panel_white", True, .50)
    f.box(14.52, 14.88, -.8, -.44, F0, 3.97, "concrete_light")                    # feet, supposed: behind the kerb, because the service road goes out under the corridor
    f.box(14.52, 14.88, .44, .8, F0, 3.97, "concrete_light")
    for q in (m, g, k):
        q.done(30)


# ---------------------------------------------------------------------------------- lower level and the stair beside bridge 3
def below(ap, b):
    m, s = Mesh("Muelle_bajo", b["name"]), Mesh("Muelle_escalera", b["name"])
    for u, x in ((31.65, 32.05), (45.45, 45.35), (57.45, 57.60)):               # corridor 1: three pairs, seen from three points of V2 (Dec 2026)
        column_white(m, u, -64.72, 3.80)
        column_white(m, x, -67.80, 3.80)
    ubox(m, 114.12, 114.48, -64.90, -64.54, F0, 3.52, "wall_white")             # the only front column of corridors 2 and 3 (V2, 304-310 s, six frames with solved cameras)
    for u in (67.4, 93.2, 113.6, 122.3, 129.6):                                 # under the hall and the equipment deck, behind the kerb: three are on V2, 93.2 and 129.6 (hidden by the blocks) supposed
        ubox(m, u - .25, u + .25, -71.55, -71.05, F0, 3.12, "concrete_light")
    for u in (136.5, 143.6):                                                    # supposed
        ubox(m, u - .25, u + .25, -71.55, -71.05, F0, 3.52, "concrete_light")
    # narrow white room beside block 2, .6 m wide on the front; its side towards bridge 3 is dark, with a pale seam: two leaves (V2, 307-310 s, four frames with solved cameras)
    ubox(m, 68.71, 69.30, -67.60, -64.62, F0, 3.52, "wall_white")
    f = east(m, 69.30)
    f.box(64.72, 67.50, -.01, .045, .02, 3.36, "panel_white")
    for a in (64.80, 66.15):
        f.box(a, a + 1.27, .03, .062, .06, 3.28, "door_navy")
    A = apron(m, 0)                                                             # strip lights under the corridors
    for u0, u1 in ((73.0, 90.0), (99.6, 120.2), (132.2, 144.4)):
        n = round((u1 - u0) / 2.4)
        for i in range(n):
            pc.strip_light(A, u0 + (u1 - u0) * (i + .5) / n, -66.5, 3.505, 1.2)
    # steel stair: landing at the door, flight towards -u, platform, last flight under the corridor
    top, zp, v0, v1 = FL - .02, 2.04, -62.84, -61.74                               # clear of the light mast at (91.6, -63.3)
    ubox(s, 92.50, 94.60, -64.02, -61.70, top - .12, top, "panel_white", "metal_grey")
    for u in (92.58, 94.50):
        for v in (-61.79, -63.88):
            ubox(s, u - .05, u + .05, v - .05, v + .05, F0, top - .11, "panel_white")
    for z0, z1 in ((1.55, 2.85), (2.85, 1.55)):
        utube(s, (92.58, -61.79, z0), (94.50, -61.79, z1), .035, "panel_white", 6)
    n = 12
    h, g = (top - zp) / n, (92.50 - 89.90) / (n - 1)
    for i in range(1, n):
        u = 92.50 - g * (i - .5)
        ubox(s, u - g / 2 - .015, u + g / 2 + .015, v0 + .01, v1 - .01, top - h * i - .045, top - h * i, "metal_grey")
    for v in (v0, v1):
        bar(s, (*F(92.54, v), top - .14), (*F(89.86, v), zp - .10), .055, .24, "panel_white")
    ubox(s, 87.70, 89.92, v0 - .02, v1 + .02, zp - .13, zp, "panel_white", "metal_grey")
    for u in (87.77, 89.85):
        for v in (v0 + .04, v1 - .04):
            ubox(s, u - .05, u + .05, v - .05, v + .05, F0, zp - .12, "panel_white")
    for v in (v0 + .04, v1 - .04):
        ubox(s, 87.78, 89.84, v - .03, v + .03, 1.12, 1.20, "panel_white")
    n = 11
    h, g = zp / n, 2.50 / (n - 1)
    for i in range(1, n):
        v = v0 - g * (i - .5)
        ubox(s, 88.71, 89.85, v - g / 2 - .015, v + g / 2 + .015, zp - h * i - .045, zp - h * i, "metal_grey")
    for u in (88.70, 89.86):
        bar(s, (*F(u, v0 + .03), zp - .12), (*F(u, v0 - 2.52), .02), .055, .22, "panel_white")
    A = apron(s, 0)
    w = dict(mat="panel_white", spacing=1.1, rails=(.35, .70))
    pc.railing(A, [(94.55, -63.95, top), (94.55, -61.75, top), (92.55, -61.75, top), (89.88, v1, zp), (87.75, v1, zp), (87.75, v0, zp), (88.70, v0, zp), (88.70, v0 - 2.50, .02)], 0, 1.05, **w)
    pc.railing(A, [(92.55, -63.95, top), (92.55, v0, top), (89.88, v0, zp), (89.88, v0 - 2.50, .02)], 0, 1.05, **w)
    for q in (m, s):
        q.done(30)


def build(ap, b):
    nodes(ap, b)
    corridors(ap, b)
    behind(ap, b)
    below(ap, b)
