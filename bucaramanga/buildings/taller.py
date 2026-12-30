"""Fittings of the hangars: leaves of rolling gates, lamps, furniture and tools of a workshop. Shapes and colours after the videos listed in research/notes_hangares.md (second pass).
Everything is written in a Frame of aptkit.pieces: a to the right for somebody who looks at the piece, b towards that person, z over the apron."""
import math

from aptkit import pieces as pc

import common as c

PISO = .02                                                                      # top of the floors where aircraft roll: the wheels stand on the ground of the simulator, 2 cm below


# ------------------------------------------------------------------------------------------------ gates
def wheel(f, a, b, r=.055, w=.045):
    f.box(a - .035, a + .035, b - w / 2 - .012, b + w / 2 + .012, r, r * 2 + .05, "metal_dark")
    f.tube((a, b - w / 2, r + PISO), (a, b + w / 2, r + PISO), r, "rubber", 8)


def leaf(f, a0, a1, top, n, mat="hg_tube", b=0.0, low=.16, r=.032, wire="chainlink", diag="", mid=(), spikes=0.0, bars=0.0, inner=None, wheels=True, wire_top=None):
    """Leaf of a gate that rolls on castors: n panels between posts, rails at `low`, `mid` and `top`. diag: "v" one diagonal in each panel, "x" both; inner: material of a second,
    thinner frame inside every panel; spikes and bars: distance between them."""
    w = (a1 - a0) / n
    for i in range(n + 1):
        f.tube((a0 + w * i, b, low - .02), (a0 + w * i, b, top), r, mat, 6)
    for z in (low, *mid, top):
        f.tube((a0, b, z), (a1, b, z), r * .9, mat, 6, caps=False)
    if wire:
        f.sheet([(a0, b - .008, low), (a1, b - .008, low), (a1, b - .008, wire_top or top), (a0, b - .008, wire_top or top)], wire)
    for i in range(n):
        x0, x1 = a0 + w * i, a0 + w * (i + 1)
        if diag == "x" or diag == "v" and i % 2 == 0:
            f.tube((x0, b, low), (x1, b, top), r * .62, mat, 5, caps=False)
        if diag == "x" or diag == "v" and i % 2:
            f.tube((x0, b, top), (x1, b, low), r * .62, mat, 5, caps=False)
        if inner:
            zs = [low, *mid, top]
            for lo, hi in zip(zs, zs[1:]):
                q = [(x0 + r + .02, b, lo + .05), (x1 - r - .02, b, lo + .05), (x1 - r - .02, b, hi - .05), (x0 + r + .02, b, hi - .05)]
                for p, e in zip(q, q[1:] + q[:1]):
                    f.tube(p, e, .016, inner, 4, caps=False)
    for step, z0, z1, r0, r1 in ((bars, low, top, .011, .011), (spikes, top, top + .22, .012, .002)):
        k = max(1, round((a1 - a0) / step)) if step else 0
        for i in range(1, k):
            x = a0 + (a1 - a0) * i / k
            f.tube((x, b, z0), (x, b, z1), r0, mat, 4, r1, caps=False)
    for i in sorted({0, n, *range(0, n + 1, 2)}) if wheels else ():
        wheel(f, a0 + w * i + (.07 if i == 0 else -.07 if i == n else 0), b)


def stack(m, origin, direction, length, count, pitch, top, n=1, side=1, wire_on=(0,), **k):
    """`count` leaves of `length` metres folded against each other: the first one starts at `origin` and runs along `direction`; the others lie `pitch` metres beside it."""
    f = pc.Frame(m, origin, direction)
    for i in range(count):
        leaf(f, 0, length, top, n, b=side * pitch * i, wheels=i in (0, count - 1), **{**k, "wire": k.get("wire", "chainlink") if i in wire_on else None})
    b = sorted((0, side * pitch * (count - 1)))
    for a in (0, length):                                                        # hinges
        for z in (.55, top - .45):
            f.box(a - .012, a + .012, *b, z - .03, z + .03, k.get("mat", "hg_tube"))


# ------------------------------------------------------------------------------------------------ lamps, signs
def bell(m, t, s, top, z, shade="aluminium", r=.21, globe=False):
    """Bell lamp on a cord; globe: the round white bulb hangs out of the bell."""
    m.tube((t, s, z + .24), (t, s, top), .010, "dark_grey", 4, caps=False)
    m.tube((t, s, z), (t, s, z + .28), r, shade, 12, .06)
    if globe:
        for lo, hi, a, b in ((-.12, -.05, .05, .105), (-.05, .02, .105, .095)):
            m.tube((t, s, z + lo), (t, s, z + hi), a, "lamp_white", 10, b)
    else:
        m.tube((t, s, z - .012), (t, s, z + .03), r * .84, "lamp_white", 12)


def letters(f, body, cap, width, a, z, mat, b, bold=.012):
    """Line of letters with the height of its capitals and the length that the photo shows, centred on (a, z)."""
    import bpy
    k = bpy.data.curves.new("measure", "FONT")
    k.body, k.size, k.offset = body, cap * 1.4, bold * cap * 1.4
    o = bpy.data.objects.new("measure", k)
    g = bpy.data.meshes.new_from_object(o)
    x = [v.co.x for v in g.vertices]
    f.text(body, cap * 1.4, a, z, mat, b, stretch=width / (max(x) - min(x)), bold=bold)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(k)
    bpy.data.meshes.remove(g)


def exit_plate(f, a, z, w=.30, h=.145, b=.012):
    """Green plate of a way out: white figure and arrow."""
    f.box(a - w / 2, a + w / 2, 0, b, z - h / 2, z + h / 2, "ink_green")
    k = h / 2
    f.art([("ink_white", [[(-.62, .18), (-.30, .18), (-.30, .46), (.02, 0), (-.30, -.46), (-.30, -.18), (-.62, -.18)], [(.20, -.70), (.36, -.70), (.44, -.24), (.56, -.70), (.72, -.70), (.56, .12), (.70, .02), (.76, .14), (.52, .40), (.30, .40), (.16, .10), (.28, .04), (.34, .16)],
                           [(.42, .48), (.56, .48), (.56, .74), (.42, .74)]])], k * 1.6, a, z, b + .002)


def papers(f, cells, frame="metal_white", b=.012):
    """Framed sheets on a wall: cells = [(a, z, width, height), ...], centre and size."""
    for a, z, w, h in cells:
        f.box(a - w / 2, a + w / 2, 0, b, z - h / 2, z + h / 2, frame)
        f.panel(a - w / 2 + .02, a + w / 2 - .02, z - h / 2 + .02, z + h / 2 - .02, b + .002, "hg_paper")
        f.panel(a - w / 2 + .05, a + w / 2 - .05, z, z + h / 2 - .05, b + .004, "hg_paper_dark")


def checks(f, a0, a1, z0, z1, cols, rows, b, dark, light, slant=0.0):
    """Chequered field, dark square at the lower left corner."""
    w, h = (a1 - a0) / cols, (z1 - z0) / rows
    for i in range(cols):
        for j in range(rows):
            x, z = a0 + w * i, z0 + h * j
            f.face([(x + slant * j * h, b, z), (x + w + slant * j * h, b, z), (x + w + slant * (j + 1) * h, b, z + h), (x + slant * (j + 1) * h, b, z + h)], light if (i + j) % 2 else dark)


# ------------------------------------------------------------------------------------------------ things that stand or hang in a workshop
def extinguisher(f, a, b=.11, z=.95, mat="red", plate=True):
    """z = foot of the bottle; on the floor with z = PISO."""
    f.tube((a, b, z), (a, b, z + .44), .072, mat, 10, caps=False)
    f.tube((a, b, z + .44), (a, b, z + .50), .072, mat, 10, .025)
    f.tube((a, b, z + .50), (a, b, z + .57), .018, "metal_dark", 6)
    f.box(a - .06, a + .05, b - .015, b + .015, z + .555, z + .585, "metal_dark")
    for p, q in (((a + .03, b, z + .54), (a + .10, b, z + .40)), ((a + .10, b, z + .40), (a + .085, b, z + .12))):
        f.tube(p, q, .010, "rubber", 5, caps=False)
    if z > .3:
        f.box(a - .03, a + .03, .0, b - .05, z + .30, z + .34, "metal_dark")
        if plate:
            f.box(a - .10, a + .10, 0, .008, z + .78, z + 1.06, "ink_red")
            f.art([("ink_white", [[(-.22, -.55), (.22, -.55), (.22, .30), (-.22, .30)], [(-.10, .36), (.42, .36), (.42, .50), (-.10, .50)]])], .10, a, z + .92, .010)


def drum(f, a, b, mat="blue", r=.29, h=.87, z=PISO):
    f.tube((a, b, z), (a, b, z + h), r, mat, 14)
    for q in (.02, .31, .60, .97):
        f.tube((a, b, z + h * q - .015), (a, b, z + h * q + .015), r * 1.035, mat, 14)
    f.tube((a + r * .55, b, z + h), (a + r * .55, b, z + h + .025), .035, "metal_dark", 6)


def cabinet(f, a0, a1, b0, b1, z1, mat="hg_furniture", z0=PISO, leaves=2, handle="metal_dark"):
    f.box(a0, a1, b0, b1, z0, z1, mat)
    w = (a1 - a0) / leaves
    for i in range(leaves):
        f.box(a0 + w * i + .02, a0 + w * (i + 1) - .02, b1 - .002, b1 + .012, z0 + .06, z1 - .03, mat)
        x = a0 + w * (i + 1) - .07 if i % 2 == 0 else a0 + w * i + .07
        f.box(x - .012, x + .012, b1 + .010, b1 + .035, (z0 + z1) / 2 - .07, (z0 + z1) / 2 + .07, handle)


def shelf(f, a0, a1, b0, b1, levels, mat="metal_grey", load=(), foot=PISO, legs=True):
    """Boards at the heights `levels` on four corner posts. load = [(level, a, width, height, material), ...]: things on them."""
    for z in levels:
        f.box(a0, a1, b0, b1, z - .025, z, mat)
    for a in (a0, a1 - .035) if legs else ():
        for b in (b0, b1 - .035):
            f.box(a, a + .035, b, b + .035, foot, max(levels) + .02, mat)
    for i, a, w, h, k in load:
        d = (b1 - b0) * .78
        f.box(a, a + w, b1 - .03 - d, b1 - .03, levels[i], levels[i] + h, k)


def table(f, a0, a1, b0, b1, h=.95, mat="hg_door_blue", top="hg_kraft", load=(), castors=True):
    """Work table: steel frame, lower rail, board; load = [(a, b, width, depth, height, material), ...]."""
    for a in (a0 + .03, a1 - .03):
        for b in (b0 + .03, b1 - .03):
            f.box(a - .025, a + .025, b - .025, b + .025, .12 if castors else PISO, h - .03, mat)
            if castors:
                wheel(f, a, b, .045)
    for z in (.30, h - .07):
        for b in (b0 + .03, b1 - .03):
            f.box(a0 + .03, a1 - .03, b - .018, b + .018, z - .02, z + .02, mat)
        for a in (a0 + .03, a1 - .03):
            f.box(a - .018, a + .018, b0 + .03, b1 - .03, z - .02, z + .02, mat)
    f.box(a0, a1, b0, b1, h - .03, h, mat, top)
    for a, b, w, d, k, q in load:
        f.box(a, a + w, b, b + d, h, h + k, q)


def toolbox(f, a, b, w=.68, d=.44, h=.92, mat="red"):
    """Roll cabinet with drawers; a, b = its left corner at the back."""
    f.box(a, a + w, b, b + d, .13, h, mat)
    n = 5
    for i in range(n):
        z0, z1 = .16 + (h - .20) * i / n, .16 + (h - .20) * (i + 1) / n - .015
        f.box(a + .02, a + w - .02, b + d - .002, b + d + .012, z0, z1, mat)
        f.box(a + .10, a + w - .10, b + d + .010, b + d + .026, z1 - .035, z1 - .018, "steel")
    f.box(a - .01, a + w + .01, b - .01, b + d + .01, h, h + .03, "dark_grey")
    for x in (a + .07, a + w - .07):
        for y in (b + .07, b + d - .07):
            wheel(f, x, y, .05)


def cart(f, a, b, w=.78, d=.42, h=.88, mat="white", load=()):
    """Trolley with three trays."""
    for z in (.18, .50, h - .06):
        f.box(a, a + w, b, b + d, z, z + .025, mat)
        for q in ((a, a + w, b, b + .015), (a, a + w, b + d - .015, b + d), (a, a + .015, b, b + d), (a + w - .015, a + w, b, b + d)):
            f.box(*q, z + .02, z + .08, mat)
    for x in (a + .015, a + w - .015):
        for y in (b + .015, b + d - .015):
            f.box(x - .014, x + .014, y - .014, y + .014, .11, h + .03, mat)
            wheel(f, x, y, .045)
    for x, y, u, v, k, z, q in load:
        f.box(a + x, a + x + u, b + y, b + y + v, (.205, .525, h - .035)[z], (.205, .525, h - .035)[z] + k, q)


def tyre(f, a, b, z=PISO, r=.29, w=.17, lying=True):
    p, q = ((a, b, z), (a, b, z + w)) if lying else ((a - w / 2, b, z + r), (a + w / 2, b, z + r))
    f.tube(p, q, r, "tyre", 16)
    for x in (p, q):
        k = .006 if x == q else -.006
        y = (x[0], x[1], x[2] + k) if lying else (x[0] + k, x[1], x[2])
        f.tube(x, y, r * .55, "aluminium", 12)


def crate(f, a0, a1, b0, b1, z0, z1, mat="hg_carton", tape=True):
    f.box(a0, a1, b0, b1, z0, z1, mat)
    if tape:
        x = (a0 + a1) / 2
        f.box(x - .03, x + .03, b0 - .002, b1 + .002, z0 + .001, z1 + .002, "hg_kraft")


def engine(f, a, b, z=.62, stand="metal_grey"):
    """Flat engine of a light aircraft (four yellow cylinders with red covers, as in the hangar of Aviacol in January 2025) on a stand with castors; the propeller flange points to +a."""
    for x in (a - .34, a + .34):
        f.tube((x, b - .30, .11), (x, b, z - .06), .022, stand, 5)
        f.tube((x, b + .30, .11), (x, b, z - .06), .022, stand, 5)
        f.tube((x, b - .30, .13), (x, b + .30, .13), .020, stand, 5)
        for y in (b - .30, b + .30):
            wheel(f, x, y, .045)
    f.tube((a - .34, b, z - .06), (a + .34, b, z - .06), .022, stand, 5)
    f.box(a - .34, a + .26, b - .13, b + .13, z - .05, z + .20, "aluminium")
    f.box(a - .28, a + .16, b - .10, b + .10, z - .16, z - .05, "metal_dark")
    for x in (a - .16, a + .10):
        for k in (-1, 1):
            f.tube((x, b + k * .13, z + .07), (x, b + k * .40, z + .07), .078, "yellow", 10)
            for i in range(4):
                y = b + k * (.17 + .05 * i)
                f.tube((x, y, z + .07), (x, y + k * .016, z + .07), .100, "yellow", 10)
            f.box(x - .07, x + .07, b + k * .40 - .02, b + k * .40 + .02, z + .01, z + .13, "red")
    f.tube((a + .26, b, z + .08), (a + .40, b, z + .08), .055, "steel", 10)
    f.tube((a + .40, b, z + .08), (a + .425, b, z + .08), .10, "steel", 12)
    for y in (b - .07, b + .07):
        f.tube((a - .34, y, z + .13), (a - .46, y, z + .13), .045, "metal_dark", 8)


def turbine(f, a, b, z=.80, stand="hg_door_blue"):
    """Small turboprop engine on a trestle: gearbox, hot section, exhaust stubs."""
    for x in (a - .50, a + .42):
        for k in (-1, 1):
            f.tube((x, b + k * .30, PISO), (x, b, z - .10), .024, stand, 5)
        f.tube((x, b - .24, .20), (x, b + .24, .20), .020, stand, 5)
    f.tube((a - .50, b, .20), (a + .42, b, .20), .020, stand, 5)
    for x0, x1, r0, r1, k in ((-.72, -.42, .16, .21, "metal_dark"), (-.42, .02, .22, .22, "steel"), (.02, .30, .245, .20, "aluminium"), (.30, .62, .20, .12, "metal_grey"), (.62, .74, .06, .06, "steel"), (.74, .765, .11, .11, "steel")):
        f.tube((a + x0, b, z + .10), (a + x1, b, z + .10), r0, k, 14, r1)
    for k in (-1, 1):
        f.tube((a + .10, b + k * .20, z + .12), (a - .04, b + k * .38, z + .16), .085, "metal_dark", 10)


def ladder(f, a, b, z1, w=.42, lean=.55, mat="hg_door_blue"):
    """Ladder that leans on the wall behind it."""
    n = max(3, round(z1 / .30))
    for k in (0, w):
        f.tube((a + k, b + lean, PISO), (a + k, b, z1), .020, mat, 5)
    for i in range(1, n):
        q = i / n
        f.tube((a, b + lean * (1 - q), PISO + (z1 - PISO) * q), (a + w, b + lean * (1 - q), PISO + (z1 - PISO) * q), .013, mat, 4, caps=False)


def steps(f, a, b, h=1.35, w=.72, mat="hg_door_blue", run=.23, deck=.60):
    """Rolling maintenance stairs with a small platform and rails: they climb towards +a. run = depth of one step."""
    n = round(h / .225)
    for k in (b, b + w):
        f.tube((a, k, .12), (a + run * n, k, h), .024, mat, 5)
        f.tube((a + run * n, k, .12), (a + run * n, k, h + .95), .024, mat, 5)
        f.tube((a + run * n + deck, k, .12), (a + run * n + deck, k, h + .95), .024, mat, 5)
        f.tube((a + .10, k, 1.02), (a + run * n, k, h + .95), .018, mat, 5)
        f.tube((a + .10, k, .18), (a + .10, k, 1.02), .018, mat, 5)
        for z in (h, h + .48, h + .95):
            f.tube((a + run * n, k, z), (a + run * n + deck, k, z), .018, mat, 5)
        f.tube((a, k, .12), (a + run * n + deck, k, .12), .024, mat, 5)
        for x in (a + .06, a + run * n + deck - .06):
            wheel(f, x, k, .06)
    for i in range(1, n + 1):
        f.box(a + run * (i - 1), a + run * i + .03, b, b + w, h * i / n - .03, h * i / n, mat)
    f.box(a + run * n, a + run * n + deck, b, b + w, h - .03, h, mat)


def bench(f, a0, a1, b0, b1, mat="hg_yellow_wood", h=.45):
    f.box(a0, a1, b0, b1, h - .04, h, mat)
    for a in (a0 + .10, a1 - .16):
        f.box(a, a + .06, b0 + .03, b1 - .03, PISO, h - .04, mat)


def chair(f, a, b, turn=0, mat="metal_dark"):
    g = f.at(a, b, 0, turn)
    g.box(-.21, .21, -.21, .21, .43, .46, mat)
    g.box(-.21, .21, -.23, -.20, .58, .86, mat)
    for x in (-.19, .19):
        g.tube((x, -.21, PISO), (x, -.215, .86), .013, "steel", 4, caps=False)
        g.tube((x, .19, PISO), (x, .19, .43), .013, "steel", 4, caps=False)


def tug(f, a, b, turn=0, mat="red"):
    """Small motor tug for light aircraft, walked behind its long handle: the handle points to +a."""
    g = f.at(a, b, 0, turn)
    g.box(-.42, .30, -.24, .24, .16, .26, mat)
    g.box(-.30, .08, -.17, .17, .26, .50, "metal_dark")
    g.tube((-.12, 0, .50), (-.12, 0, .60), .11, mat, 10)
    for y in (-.27, .27):
        g.tube((-.28, y - .06, .15 + PISO), (-.28, y + .06, .15 + PISO), .15, "tyre", 12)
        g.box(-.62, -.40, y * .55 - .02, y * .55 + .02, .10, .17, mat)
    g.tube((.26, 0, .24), (1.05, 0, 1.02), .020, mat, 6)
    g.tube((1.05, -.18, 1.02), (1.05, .18, 1.02), .016, "rubber", 6)


def hand_truck(f, a, b, mat="red", lean=.22):
    """Two-wheel truck against a wall."""
    for k in (0, .36):
        f.tube((a + k, b + lean, .14), (a + k, b, 1.18), .016, mat, 5)
        f.tube((a + k - .02, b + lean + .04, .13), (a + k + .02, b + lean + .04, .13), .11, "tyre", 10)
    for q in (.25, .55, .85):
        f.tube((a, b + lean * (1 - q), .14 + 1.04 * q), (a + .36, b + lean * (1 - q), .14 + 1.04 * q), .012, mat, 4, caps=False)
    f.box(a - .02, a + .38, b + lean, b + lean + .24, .05, .065, mat)


def bucket(f, a, b, mat="blue", z=PISO, h=.36):
    f.tube((a, b, z), (a, b, z + h), .13, mat, 12, .155)


def warning_post(f, a, b, h=1.0):
    """Post with yellow and black bands on a round foot."""
    f.tube((a, b, PISO), (a, b, PISO + .05), .17, "rubber", 12)
    for i in range(5):
        f.tube((a, b, .06 + (h - .06) * i / 5), (a, b, .06 + (h - .06) * (i + 1) / 5), .032, "yellow" if i % 2 == 0 else "black", 8, caps=i == 4)
