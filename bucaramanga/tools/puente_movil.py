"""Moving part of the five boarding bridges of SKBG for X-Plane 11, which has no jetways of its own: one animated OBJ per bridge, without plugins.

    zsh slot.sh Blender -b --factory-startup --python-exit-code 1 --python tools/puente_movil.py -- airport-scenery/scripts bucaramanga/airport.json bake [--quick]
    python3 tools/puente_movil.py airport-scenery/scripts bucaramanga/airport.json write          (numpy)
    python3 tools/puente_movil.py airport-scenery/scripts bucaramanga/airport.json test [stops]   (numpy)

Method of SKAR (airport-scenery/references/jetway.md): the bridge is guided by data the simulator already has: parking brake, N1 of engine 1, heading, position of the aircraft and
distance from the nose wheel to the centre of gravity. Every combination has its own group and exactly one group is drawn at any time.

Local frame: the one of buildings/puentes.py. Origin on the axis of the rotunda, x = +v (towards the runway), y = +u (towards the aircraft), z over the apron.
In the OBJ x = x, y = z, z = -y, so the object is placed with heading 100.672 (the bearing of +u) and a positive rotation about 0 1 0 is the angle alfa of the tunnel, from +v towards +u."""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("puentes", os.path.join(HERE, "buildings", "puentes.py"))
puentes = importlib.util.module_from_spec(_s)
_s.loader.exec_module(puentes)
Local, F, U, V, BRIDGES, FLOOR, MOUTH = (getattr(puentes, k) for k in ("Local", "F", "U", "V", "BRIDGES", "FLOOR", "MOUTH"))

HEADING = 100.672                                                               # of the objects: the bearing of +u
STAND = 10.672                                                                  # true heading of a parked aircraft
# ---------------------------------------------------------------------------------- measures of the moving part, metres (research/evidence.md; hidden parts are supposed)
STEP = -.30                                                                     # floor of the outer tunnel and of the cabin under the line of the floor of the rotunda
T1_END = 14.0                                                                   # end of the inner tunnel, distance from the rotunda
OPEN, CLOSED, LIFT, END = -13.2, -10.35, -4.45, -1.30                           # outer tunnel, from the axis of the cabin: start of the open truss, start of the glass, lift columns, end
DRUM, FRONT = 1.52, 3.55                                                        # radius of the cabin; from its axis to the rubber bumper
WHEEL = .48                                                                     # radius of the tyres
HINGE, RUN, RISE = -2.10, 5.00, 3.42                                            # stairs: hinge from the axis of the cabin, horizontal run and height of the model
FREE, BACK = -.20, -.20                                                         # travel of the bellows from the docked position: parked, and when it leaves the door
NEAR, FAR = 600, 6000                                             # the table of cases is only read near; beyond, the bridge is drawn parked
PIECES = ["T1", "T1X", "T2", "CAB", "FUE", "RUE", "ESC", "CUBE", "CAM", "BAR", "N1", "N2", "N3", "N4", "N5"]
SITE = {p: (0.0, 24.0 * i) for i, p in enumerate(PIECES)}                       # for the bake each piece stands alone, so that none hides another
LIFTED = {"T1": FLOOR, "T1X": FLOOR, "T2": FLOOR, "CAB": 3.45, "FUE": 3.45, "RUE": WHEEL, "ESC": RISE, "CUBE": FLOOR, "CAM": FLOOR, "BAR": FLOOR, **{f"N{i}": 3.45 for i in range(1, 6)}}     # height of each piece in the bake
MODEL = "OBJ_PuenteMovil"
TEXTURE = "SKBG_Puente"


# ================================================================================== geometry (Blender)
class Piece(Local):
    def __init__(self, m, name):
        (x, y), self.dz = SITE[name], LIFTED[name]
        super().__init__(m, lambda a, b: (x + a, y + b))

    def p(self, q):
        return (*self.at(q[0], q[1]), q[2] + self.dz)

    def slab(self, x0, x1, y0, y1, z0, z1, mat, seams=0.0, edge=.02):
        """Roof of sheet with transverse seams."""
        self.box(x0, x1, y0, y1, z0, z1, mat)
        n = round((x1 - x0) / seams) if seams else 0
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            self.box(x - .03, x + .03, y0, y1, z1, z1 + edge, mat, bottom=False)

    def outline(self, line, y0, y1, mat, cap=None):
        """Side view [(x, z), ...] counter-clockwise seen from -y, extruded along y."""
        n = len(line)
        self.face([(x, y0, z) for x, z in line], cap or mat)
        self.face([(x, y1, z) for x, z in line][::-1], cap or mat)
        for i in range(n):
            (a, b), (c, d) = line[i], line[(i + 1) % n]
            self.face([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], mat)


def glass_side(P, x0, x1, y, z0, z1, mat, joints, g):
    """Large sheets of dark glass on one side (g = -1 or 1), with their joints and the small round fixings of the pictures."""
    q = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    P.face(q if g < 0 else q[::-1], mat)
    n = max(1, round((x1 - x0) / joints))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        q = [(x - .012, y + g * .004, z0), (x + .012, y + g * .004, z0), (x + .012, y + g * .004, z1), (x - .012, y + g * .004, z1)]
        P.face(q if g < 0 else q[::-1], "bridge_slot")
        for z in (z0 + .55, z1 - .55):
            P.box(x - .03, x + .03, y, y + g * .02, z - .03, z + .03, "aluminium")


def tunnel(P, x0, x1, w, low, chord, z0, z1, top, mat, joints=1.45, seams=1.45, glass_end=None):
    """Tunnel of rectangular section: w half width, low: underside of the recessed frame, chord..z0: lower chord, z0..z1: glass, top: roof."""
    e = glass_end or x1
    P.box(x0, x1, -w + .16, w - .16, low, chord + .06, "bridge_beige")
    for g in (-1, 1):
        P.box(x0, x1, g * (w - .20), g * (w + .03), chord, z0, "bridge_white")
        P.box(x0, x1, g * (w + .03), g * (w + .045), chord + .10, chord + .14, "bridge_strip")
        glass_side(P, x0, e, g * w, z0, z1, mat, joints, g)
        if e != x1:
            P.box(e, x1, g * (w - .05), g * (w + .03), z0, z1, "bridge_white")
        P.box(x0, x1, g * (w - .05), g * (w + .03), z1, top - .05, "bridge_white")
    P.slab(x0, x1, -w - .05, w + .05, top - .05, top, "bridge_roof", seams)
    for x, back in ((x0, True), (x1, False)):                                   # end walls
        q = [(x, -w, chord), (x, w, chord), (x, w, top - .05), (x, -w, top - .05)]
        P.face(q[::-1] if back else q, "bridge_rim")


def loop(P, a, b, drop, mat="rubber", r=.022, n=7):
    """Cable that hangs between two points."""
    P.pipe([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n - drop * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)], r, mat, 4)


def rail(P, x0, x1, y, z, h=.95, bend=.32, mid=True, mat="bridge_white"):
    """Service handrail on the roof with its two round corners."""
    line = [(x0, z)] + [(x0 + bend * (1 - math.cos(t)), z + h - bend * (1 - math.sin(t))) for t in (0, .5, 1.05, math.pi / 2)]
    line += [(x1 - bend * (1 - math.cos(t)), z + h - bend * (1 - math.sin(t))) for t in (math.pi / 2, 1.05, .5, 0)] + [(x1, z)]
    P.pipe([(a, y, b) for a, b in line], .022, mat, 5)
    if mid:
        P.pipe([(x0, y, z + h * .5), (x1, y, z + h * .5)], .018, mat, 4)
        P.pipe([((x0 + x1) / 2, y, z), ((x0 + x1) / 2, y, z + h)], .018, mat, 4)


def _T1(P):
    """Inner tunnel, hinged at the rotunda: portal, curtains that slide inside the fixed one, glass, rail of the cables."""
    # portal
    w, z1 = 1.18, 2.76
    P.box(1.16, 1.80, -w, w, -.26, -.03, "bridge_white")
    for g in (-1, 1):
        P.box(1.16, 1.80, g * .93, g * w, -.03, 2.40, "bridge_white")
        P.box(1.80, 2.14, g * .90, g * .985, -.02, 2.54, "bridge_strip")
        P.box(1.775, 1.81, g * .95, g * (w + .012), -.20, 2.62, "bridge_rim")
        a0, a1 = (MOUTH - 4, MOUTH + 33) if g > 0 else (-MOUTH - 33, -MOUTH + 4)
        P.curtain(1.235, a0, a1, -.005, 2.56, "bridge_curtain_dark", 5.0, .018)
        k = math.radians(MOUTH - 4)
        q = [(1.235 * math.cos(k), g * 1.235 * math.sin(k)), (1.17, g * 1.00)]                                     # its last leaf, up to the portal
        P.face([(*q[0], -.005), (*q[1], -.005), (*q[1], 2.56), (*q[0], 2.56)][::g], "bridge_curtain_dark", True)
    P.box(1.16, 1.80, -w, w, 2.40, z1 - .06, "bridge_white")
    P.box(1.02, 1.88, -w - .03, w + .03, z1 - .06, z1, "bridge_roof")
    P.box(1.18, 1.79, -.93, .93, -.03, .006, "bridge_floor", bottom=False)
    for g in (-1, 1):
        P.pipe([(.06, g * .03, 2.80), (1.12, g * .92, 2.765)], .013, "bridge_rim", 4)
    P.box(-.10, .12, -.05, .05, 2.77, 2.83, "bridge_rim")
    tunnel(P, 1.80, T1_END, .92, -.24, -.02, .28, 2.30, 2.58, "bridge_glass_in")
    # rail with the hanging cables
    P.box(2.45, 8.70, -.42, -.32, -.76, -.64, "bridge_white")
    P.box(2.45, 8.70, .32, .42, -.76, -.64, "bridge_white")
    for x in (2.60, 4.70, 8.40):
        for y in (-.37, .37):
            P.box(x - .05, x + .05, y - .05, y + .05, -.64, -.23, "bridge_white")
        P.box(x - .04, x + .04, -.37, .37, -.74, -.66, "bridge_white")
    P.box(2.60, 8.40, -.13, .03, -.73, -.68, "bridge_white")                                                          # carries the loops from beam to beam (supposed)
    for i in range(5):
        loop(P, (2.75 + i * .95, -.10 + .1 * (i % 2), -.72), (3.50 + i * .95, -.10 + .1 * (i % 2), -.72), .34)


def _T1X(P):
    """Third section, inside the other two: it only comes out for the farthest stops (supposed; the real bridge does not serve them)."""
    tunnel(P, T1_END - 7.6, T1_END - .02, .885, -.20, .02, .32, 2.26, 2.50, "bridge_glass_in", 1.5, 1.5)


def _T2(P):
    """Outer tunnel: open truss, long glass, lift columns, short glass, service door with its landing. x from the axis of the cabin."""
    w, low, chord, z0, z1, top = 1.05, -.56, -.12, .18, 2.32, 2.74
    # open truss around the inner tunnel
    posts = (OPEN + .06, -11.75, CLOSED + .02)
    for g in (-1, 1):
        P.box(OPEN, CLOSED, g * (w - .05), g * (w + .03), chord, z0, "bridge_white")
        P.box(OPEN, CLOSED, g * (w - .05), g * (w + .03), 2.42, top - .06, "bridge_white")
        for x in posts:
            P.box(x - .06, x + .06, g * (w - .05), g * (w + .035), z0, 2.42, "bridge_white")
            P.box(x - .04, x + .04, g * (w - .13), g * (w - .05), -.36, chord, "bridge_strip")
        for a, b in zip(posts, posts[1:]):
            P.bar((a + .05, g * (w - .005), 2.40), (b - .05, g * (w - .005), z0 + .02), .06, .085, "bridge_white")
    for x in posts:
        P.box(x - .05, x + .05, -w, w, 2.62, top - .02, "bridge_white")
        P.box(x - .05, x + .05, -w + .06, w - .06, -.38, -.27, "bridge_strip")
    for a, b, g in ((posts[0], posts[1], 1), (posts[1], posts[2], -1)):
        P.bar((a, -g * (w - .06), 2.68), (b, g * (w - .06), 2.68), .05, .05, "bridge_white")
    # closed tunnel
    tunnel(P, CLOSED, END, w, low, chord, z0, z1, top, "bridge_glass", glass_end=-1.62)
    P.box(CLOSED - .03, CLOSED + .02, -w - .07, w + .07, top - .06, top + .035, "bridge_strip")
    # mouth towards the cabin, seen through its opening
    P.face([(END + .012, -.86, STEP), (END + .012, .86, STEP), (END + .012, .86, 1.95), (END + .012, -.86, 1.95)], "bridge_glass_in")
    P.box(END, END + .05, -1.0, 1.0, 1.95, 2.10, "bridge_white")
    for g in (-1, 1):
        P.box(END, END + .05, g * .86, g * 1.0, STEP - .10, 2.10, "bridge_white")
    # closing leaf of the drum on the side of the aircraft
    P.box(END - .02, -1.10, w - .02, w + .03, STEP - .14, 2.30, "bridge_white")
    P.curtain(DRUM + .035, 113, 139, STEP - .06, 2.28, "bridge_curtain", 5.0, 0, "bridge_slot", "interior_wall")
    # lift columns
    for g in (-1, 1):
        x, y = LIFT, g * 1.30
        P.box(x - .20, x + .20, y - .20, y + .20, -1.27, 3.20, "bridge_white")
        P.box(x - .225, x + .225, y - .225, y + .225, 3.18, 3.24, "bridge_white")
        P.box(x - .17, x + .20, y - .19, y + .19, 3.24, 3.54, "bridge_white")
        P.box(x - .235, x + .235, y - .235, y + .235, -1.31, -1.21, "bridge_white")
        P.tube((x, y, -1.33), (x, y, -1.27), .15, "bridge_rim", 12)
        P.box(x - .26, x + .26, g * .86, g * 1.14, low + .10, chord + .02, "bridge_white")
        P.pipe([(x + .24, y, -1.0), (x + .24, y, 2.6)], .022, "bridge_strip", 5)
    P.pipe([(LIFT, -1.12, 3.10), (LIFT, 1.12, 3.10)], .055, "bridge_white", 8)
    P.box(LIFT - .16, LIFT + .16, -1.12, 1.12, low - .24, low, "bridge_white")
    # on the roof: camera housing, dark box, white tube across
    P.box(-3.05, -2.10, .38, .64, top + .06, top + .32, "bridge_white")
    P.box(-2.10, -2.085, .42, .60, top + .10, top + .28, "black")
    for x in (-2.80, -2.35):
        P.box(x - .05, x + .05, .44, .58, top, top + .06, "metal_grey")
    P.box(-2.98, -2.46, -.42, .10, top, top + .56, "bridge_rim")
    P.box(-3.00, -2.44, -.44, .12, top + .56, top + .59, "bridge_strip")
    P.tube((-3.34, -.16, top + .50), (-3.34, 1.04, top + .50), .085, "bridge_white", 12)
    for y in (.02, .86):
        P.box(-3.37, -3.31, y - .03, y + .03, top, top + .44, "metal_grey")
    # under the floor: beams, electric cabinet, lamp, pipes and hanging cables
    for y in (-.62, .62):
        P.box(CLOSED + .8, LIFT - .26, y - .07, y + .07, low - .16, low + .02, "bridge_white")
    P.box(-4.05, -1.95, -.62, .62, low - .66, low + .02, "bridge_beige")
    P.box(-4.02, -1.98, .62, .635, low - .60, low - .12, "bridge_strip")
    P.box(-1.98, -1.90, .30, .50, low - .30, low - .16, "metal_dark")
    P.box(-1.90, -1.885, .32, .48, low - .28, low - .18, "lamp_white")
    for y in (.80, .86):
        P.pipe([(CLOSED + .2, y, low - .03), (-2.0, y, low - .03)], .025, "metal_grey", 5)
    for a, b, y, d in ((-9.0, -8.2, .84, .50), (-8.0, -7.3, .86, .42), (-6.9, -6.1, .84, .55), (-5.9, -5.2, .86, .46), (-4.9, -4.0, .84, .60)):
        loop(P, (a, y, low), (b, y, low), d)
    loop(P, (-2.66, 1.02, chord), (-2.46, 1.02, chord), 1.90, n=10)
    loop(P, (-2.46, 1.00, chord), (LIFT + .20, 1.12, -1.12), 1.05, n=10)
    P.box(-2.62, -2.50, .92, 1.00, -1.10, chord, "bridge_white")
    loop(P, (-1.95, 1.14, 1.55), (-1.70, 1.16, 1.35), 1.35, n=8)
    loop(P, (-1.90, 1.16, 1.50), (-1.45, 1.22, -.30), .95, n=8)
    P.box(-2.10, -1.80, 1.04, 1.17, 1.52, 1.64, "bridge_white")
    # service door: housing beside the drum, leaf with a window
    y0, y1, a, b, t = -1.62, -1.02, -2.10, -.42, 2.70
    P.box(a, b, y0, y1, STEP - .16, t, "bridge_white")
    P.box(a - .03, b + .03, y0 - .03, y1, t, t + .04, "bridge_roof")
    P.box(-1.24, -.46, y0 - .02, y0, STEP + .02, STEP + 2.34, "bridge_strip")
    P.box(-1.20, -.50, y0 - .03, y0 - .02, STEP + .06, STEP + 2.30, "bridge_white")
    P.box(-1.00, -.55, y0 - .04, y0 - .03, STEP + 1.52, STEP + 2.22, "bridge_rim")
    P.box(-.97, -.58, y0 - .046, y0 - .04, STEP + 1.55, STEP + 2.19, "bridge_glass")
    P.box(-1.17, -1.12, y0 - .09, y0 - .03, STEP + .95, STEP + 1.12, "metal_dark")
    P.box(-1.52, -1.38, y0 - .09, y0, STEP + 1.30, STEP + 1.62, "metal_grey")
    # landing
    z, o0, o1, f = STEP - .02, y0 - .02, -2.36, -.15
    P.box(HINGE, f, o1, o0, z - .10, z - .03, "bridge_white", top="bridge_floor")
    for y in (o0 - .03, o1 + .03):
        P.box(HINGE, f, y - .03, y + .03, z - .16, z + .01, "bridge_white")
    P.box(HINGE, HINGE + .06, o1, o0, z - .16, z, "bridge_white")
    P.box(f - .06, f, o1, o0, z - .16, z, "bridge_white")
    for x in (HINGE + .25, -.75):
        P.bar((x, -1.04, z - .62), (x, o1 + .20, z - .12), .06, .08, "bridge_white")
        P.box(x - .04, x + .04, -1.06, -.96, z - .70, z - .10, "bridge_white")
    for h in (.55, 1.05):
        line = [(HINGE + .03, o1 + .04), (f - .30, o1 + .04), (f - .12, o1 + .11), (f - .04, o1 + .28), (f - .04, o0 - .04)]
        P.pipe([(*q, z + h) for q in line], .022, "bridge_white", 5)
    for q in ((HINGE + .03, o1 + .04), (-1.30, o1 + .04), (f - .30, o1 + .04), (f - .04, o1 + .28), (f - .04, o0 - .04)):
        P.pipe([(*q, z), (*q, z + 1.05)], .022, "bridge_white", 5)
    P.pipe([(HINGE + .03, o0 - .05, z), (HINGE + .03, o0 - .05, z + 1.05), (a - .10, o0 - .05, z + 1.05), (a - .10, o0 - .05, z + .52), (HINGE + .03, o0 - .05, z + .52)], .022, "bridge_white", 5)


def _CAB(P):
    """Rotating cabin: drum with its curtain, white front with side windows, inclined upper part, platform with the bumper. x towards the aircraft."""
    P.disc(DRUM + .05, -.22, -.03, "bridge_white", 40)
    P.disc(DRUM - .03, -.03, 0, "bridge_floor", 36, bottom=False)
    P.disc(.55, -.52, -.22, "bridge_white", 20)
    for k in (-200, 50):                                                        # curtain: long side, and the short leaf on the other side
        P.curtain(DRUM, k, k + (150 if k < 0 else 20), -.05, 2.62, "bridge_curtain", 5.0, 0, "bridge_slot", "interior_wall")
    P.disc(DRUM + .06, 2.60, 2.67, "bridge_rim", 40)
    P.disc(DRUM + .06, 2.67, 2.72, "bridge_roof", 40, bottom=False)
    P.disc(DRUM + .06, 2.72, 2.78, "bridge_roof", 40, r1=.4, bottom=False)
    w, x0, x1, z1 = 1.86, 1.85, 2.72, 2.62
    c, s = DRUM * math.cos(math.radians(50)), DRUM * math.sin(math.radians(50))
    for g in (-1, 1):
        # slats between the drum and the front
        n = 6
        for i in range(n):
            q = lambda f: (c + (x0 - c) * f, g * (s + (w - .06 - s) * f))
            a, b = q(i / n), q((i + 1) / n)
            f = [(*a, -.05), (*b, -.05), (*b, z1), (*a, z1)]
            P.face(f if g < 0 else f[::-1], "bridge_curtain")
            d = [(u, v - g * .03, z) for u, v, z in f]
            P.face(d[::-1] if g < 0 else d, "interior_wall")
            if i:
                k = (q(i / n - .02), q(i / n + .02))
                f = [(k[0][0], k[0][1] + g * .004, -.05), (k[1][0], k[1][1] + g * .004, -.05), (k[1][0], k[1][1] + g * .004, z1), (k[0][0], k[0][1] + g * .004, z1)]
                P.face(f if g < 0 else f[::-1], "bridge_slot")
        # white side panel with its window
        P.box(x0, x1, g * (w - .07), g * w, -.14, z1, "bridge_white")
        P.box(2.02, 2.52, g * w, g * (w + .012), 1.02, 1.82, "bridge_rim")
        P.box(2.06, 2.48, g * (w + .012), g * (w + .018), 1.06, 1.78, "bridge_glass")
        P.box(2.06, 2.48, g * (w - .078), g * (w - .07), 1.06, 1.78, "bridge_glass")
        P.box(x1 - .06, x1 + .03, g * (w - .10), g * (w + .01), -.10, z1 + .05, "bridge_strip")
    # ceiling, upper front that leans forward, transverse box behind it
    P.box(.55, 2.62, -w + .07, w - .07, 2.56, 2.62, "ceiling")
    P.box(1.30, 2.72, -w, w, 2.62, 2.70, "bridge_roof")
    P.outline([(2.61, 2.66), (2.72, 2.66), (3.13, 3.44), (3.02, 3.44)], -w + .05, w, "bridge_white")
    P.outline([(2.26, 2.64), (2.74, 2.64), (3.15, 3.45), (2.42, 3.45)], -w, -w + .05, "bridge_white")
    P.box(2.98, 3.16, -w - .01, w + .01, 3.43, 3.47, "bridge_roof")
    lean = lambda h: 2.61 + (h - 2.66) * .41 / .78
    for i in range(11):
        y = -w + .20 + i * (2 * w - .36) / 10
        P.solid([(lean(2.94) - .035, y - .035, 2.94), (lean(2.94) + .02, y - .035, 2.94), (lean(2.94) + .02, y + .035, 2.94), (lean(2.94) - .035, y + .035, 2.94)],
                [(lean(3.42) - .035, y - .035, 3.42), (lean(3.42) + .02, y - .035, 3.42), (lean(3.42) + .02, y + .035, 3.42), (lean(3.42) - .035, y + .035, 3.42)], "bridge_white")
    P.outline([(2.24, 2.66), (2.66, 2.66), (2.80, 2.96), (2.24, 2.96)], -w + .05, w - .02, "bridge_white")
    P.outline([(1.62, 2.82), (2.10, 2.82), (2.10, 2.96), (1.62, 2.88)], -w + .10, w - .45, "bridge_white")
    for y in (-w + .40, 0, w - .75):
        P.box(1.68, 2.04, y - .04, y + .04, 2.69, 2.83, "bridge_strip")
    P.box(2.40, 2.60, -.13, .13, 2.95, 3.04, "bridge_rim")
    P.disc(.10, 3.04, 3.16, "bridge_white", 12, r1=.05, bottom=False, x=2.50)
    P.box(.75, 1.75, -.06, .06, 2.535, 2.561, "lamp_bridge_cabin")
    P.box(2.05, 2.15, -.60, .60, 2.535, 2.561, "lamp_bridge_cabin")
    # first fold of the bellows, fixed to the front: the rest slides over it
    back = [(h + (.36 if i > 5 else .02 * (i > 4)), x) for i, (h, x) in enumerate(zip(HEIGHTS, WALL))]
    _ribs(P, back, [(h, x + .30) for h, x in back], (3.07, 3.34), (3.37, 3.33), 1.58, 1.62, 1)
    # platform and bumper
    P.box(1.0, FRONT - .10, -1.76, 1.76, -.20, -.03, "bridge_white")
    P.box(1.0, FRONT - .12, -1.72, 1.72, -.03, .002, "bridge_floor", bottom=False)
    P.box(FRONT - .10, FRONT, -1.55, 1.55, -.18, .01, "rubber")
    for i in range(12):
        P.box(FRONT - .20, FRONT - .10, -1.56 + i * .26, -1.30 + i * .26, .002, .006, "yellow" if i % 2 else "black", bottom=False)
    for y in (-1.45, 1.45):                                                     # lattice under the platform
        P.pipe([(.40, y * .75, -.26), (1.25, y, -.62), (2.95, y, -.62), (FRONT - .15, y, -.20)], .035, "bridge_white", 5)
        for a, b in ((1.25, 1.70), (2.15, 1.70), (2.15, 2.60), (2.95, 2.60)):
            P.pipe([(a, y, -.62), (b, y, -.20)], .022, "bridge_white", 4)
    P.pipe([(1.25, -1.45, -.62), (1.25, 1.45, -.62)], .035, "bridge_white", 5)
    P.pipe([(2.95, -1.45, -.62), (2.95, 1.45, -.62)], .035, "bridge_white", 5)
    P.box(2.70, 3.02, 1.02, 1.36, -1.02, -.20, "bridge_white")                   # leg with the sensor of the height
    P.box(2.72, 3.00, 1.05, 1.33, -1.08, -1.02, "bridge_rim")
    P.box(3.20, 3.44, -1.30, -1.02, -.42, -.20, "bridge_strip")
    # desk of the operator
    P.box(1.62, 2.30, -1.70, -1.12, 0, 1.00, "bridge_strip")
    P.solid([(1.62, -1.70, 1.00), (2.30, -1.70, 1.00), (2.30, -1.12, 1.00), (1.62, -1.12, 1.00)], [(1.62, -1.70, 1.26), (2.30, -1.70, 1.26), (2.30, -1.12, 1.06), (1.62, -1.12, 1.06)], "bridge_rim", bottom=False)
    # red light
    P.box(3.05, 3.11, -.48, -.42, 3.46, 3.60, "metal_grey")
    P.tube((3.08, -.45, 3.60), (3.08, -.45, 3.74), .055, "lamp_bridge_red", 10)


NUMBER_AT, NUMBER_SIZE, NUMBER_TURN = (2.50, -1.62, 4.10), (1.34, .80, .32), -74.0          # box of the number: centre, width x height x depth, direction of its faces from the front


def _number(P, digit):
    """Lit box with the number on both faces. It is parallel to the pier when the bridge is parked."""
    import common
    (x, y, z), (w, h, d), a = NUMBER_AT, NUMBER_SIZE, math.radians(NUMBER_TURN)
    n, r = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    q = lambda e, f, k: (x + n[0] * e + r[0] * f, y + n[1] * e + r[1] * f, z + k)
    corner = lambda e, f: [(e, -f), (e, f), (-e, f), (-e, -f)]
    P.box(x - .05, x + .05, y - .05, y + .05, 2.94, z - h / 2 + .04, "bridge_rim")                                  # its post and strut
    P.bar((3.02, y, 3.40), (x + .02, y, z - h / 2 - .04), .05, .05, "bridge_rim")
    P.solid([q(*c, -h / 2) for c in corner(d / 2, w / 2)], [q(*c, h / 2) for c in corner(d / 2, w / 2)], "bridge_white")
    for g in (1, -1):
        e, f, k = g * (d / 2 + .004), w / 2 - .045, h / 2 - .045
        P.face([q(e, -f * g, -k), q(e, f * g, -k), q(e, f * g, k), q(e, -f * g, k)], "lamp_bridge_number")
        at = P.p(q(g * (d / 2 + .010), 0, -.012))
        P.m.text(digit, .98, at, (n[0] * g, n[1] * g, 0), "ink_black", 0.0, "CENTER", 1.05, 0.0, common.DIN, 2, .02)


def _ribs(P, back, front, top0, top1, y0, y1, N, lip=False):
    """Bellows between two profiles [(height, x), ...]: folds, light edges of the ribs, and the inside."""
    def ring(f, y):
        side = [(b[1] + (a[1] - b[1]) * f, b[0] + (a[0] - b[0]) * f) for a, b in zip(front, back)]
        t = (top0[0] + (top1[0] - top0[0]) * f, top0[1] + (top1[1] - top0[1]) * f)
        k = (y - y0) * .8
        return [(x, -y, z) for x, z in side] + [(t[0], -y + .20, t[1] + k), (t[0], y - .20, t[1] + k)] + [(x, y, z) for x, z in side[::-1]]

    def inner(q, top):                                                         # the same point on the inside face, 15 mm behind
        return q[0], q[1] - math.copysign(.015, q[1]), q[2] - .015 * top

    for f in (0,) if lip else (0, 1):                                           # rear edge closed, and the front one where there is no lip
        edge = ring(f, y0)
        for j in range(len(edge) - 1):
            a, b = edge[j], edge[j + 1]
            q = [a, b, inner(b, j + 1 in (7, 8)), inner(a, j in (7, 8))]
            P.face(q[::-1] if f else q, "bridge_bellows")
    a, b = ring(0, y0), ring(1, y0)                                             # inside: one smooth skin
    for j in range(len(a) - 1):
        k, l = j in (7, 8), j + 1 in (7, 8)
        P.face([inner(a[j], k), inner(a[j + 1], l), inner(b[j + 1], l), inner(b[j], k)], "bridge_bellows")
    for i in range(N):
        a, b, c = ring(i / N, y0), ring((i + .5) / N, y1), ring((i + 1) / N, y0)
        for u, v in ((a, b), (b, c)):
            for j in range(len(u) - 1):
                P.face([u[j], v[j], v[j + 1], u[j + 1]], "bridge_bellows")
        p, q = ring((i + .5) / N - .06 / N, y1 + .004), ring((i + .5) / N + .06 / N, y1 + .004)
        for j in range(len(p) - 1):
            P.face([p[j], q[j], q[j + 1], p[j + 1]], "bridge_bellows_edge")
    if lip:
        edge = [(x + .015, y, z) for x, y, z in ring(1.0, y0 + .04)]
        for part, mat in ((edge[:8], "bridge_bellows"), (edge[6:10], "bridge_bellows_edge"), (edge[8:], "bridge_bellows")):
            P.pipe(part, .045 if len(part) > 4 else .05, mat, 5)


HEIGHTS = (-.10, .45, 1.0, 1.5, 2.0, 2.45, 2.84)                                # of the points of the side of the bellows; the last ones belong to the part that leans forward
WALL = (2.70, 2.70, 2.70, 2.70, 2.70, 2.71, 2.90)                               # where the bellows start: the white front, and its leaning wall above
SKIN = (3.70, 3.66, 3.70, 3.84, 4.13, 4.48, 4.72)                               # the lip, docked: it follows the round body of the aircraft, pressed some centimetres into it, and leans over it


def _FUE(P):
    """Bellows in the docked position: every rib follows the round profile of the aircraft, the top leans over it."""
    back = [(h + (.36 if i > 5 else .02 * (i > 4)), x + .20) for i, (h, x) in enumerate(zip(HEIGHTS, WALL))]
    _ribs(P, back, list(zip(HEIGHTS, SKIN)), (3.30, 3.36), (4.78, 3.02), 1.64, 1.78, 9, True)


def _RUE(P):
    """Drive: inner lift columns, cross beam, turning gear and carriage with two wheels. Origin on the axle."""
    for g in (-1, 1):
        y = g * 1.30
        P.box(-.13, .13, y - .13, y + .13, .92, 3.35, "bridge_steel")
        P.box(-.19, .19, y - .19, y + .19, .60, 1.00, "bridge_white")
        P.box(-.17, .17, g * .60, g * 1.12, .62, .98, "bridge_white")
        P.box(-.20, .20, g * 1.10, g * 1.115, .60, 1.00, "yellow")
        P.tube((0, y + g * .19, .74), (0, y + g * .27, .74), .055, "lamp_bridge_amber", 10)
    P.box(-.40, .40, -.62, .62, .52, 1.10, "bridge_white")
    P.box(-.36, .36, -.58, .58, 1.10, 1.14, "bridge_strip")
    for g in (-1, 1):
        for y in (-.44, .44):
            for z in (.64, .96):
                P.tube((g * .40, y, z), (g * .415, y, z), .03, "bridge_rim", 8)
        P.box(g * .40, g * .412, -.18, .18, .66, .92, "bridge_strip")
    P.tube((0, 0, .20), (0, 0, .52), .27, "bridge_steel", 18)
    P.box(-.20, .20, -.98, .98, -.14, .20, "bridge_white")
    P.box(-.46, .46, -.34, .34, -.18, .12, "bridge_white")
    for g in (-1, 1):
        y = g * 1.20
        r, h = WHEEL, .17
        P.tube((0, y - h + .05, 0), (0, y + h - .05, 0), r, "tyre", 26, caps=False)
        for q in (-1, 1):
            P.tube((0, y + q * (h - .05), 0), (0, y + q * h, 0), r, "tyre", 26, r - .05, caps=False)
            f = [(math.cos(2 * math.pi * i / 26) * (r - .05), y + q * h, math.sin(2 * math.pi * i / 26) * (r - .05)) for i in range(26)]
            P.face(f if q < 0 else f[::-1], "tyre")
            P.tube((0, y + q * (h - .01), 0), (0, y + q * (h + .03), 0), .27, "bridge_white", 18)
            P.tube((0, y + q * (h + .03), 0), (0, y + q * (h + .08), 0), .12, "bridge_white", 12)
        P.tube((0, g * .92, 0), (0, y, 0), .09, "bridge_steel", 10)
        P.box(g * .24, g * .60, .30 * g - .16, .30 * g + .16, -.14, .22, "bridge_rim")
        x = g * .70                                                             # guard near the ground
        P.pipe([(x, -1.42, -.30), (x, 1.42, -.30)], .025, "bridge_white", 5)
        for y in (-.60, .60):
            P.pipe([(g * .18, y, -.05), (g * .45, y, -.08), (x, y, -.30)], .025, "bridge_white", 5)
        P.pipe([(x, -.30, -.30), (x, -.30, -.08), (x, -.12, -.02), (x, .06, -.08), (x, .06, -.30)], .022, "bridge_white", 5)


def _ESC(P):
    """Service stairs, hinged at the landing; a small wheel keeps their foot on the ground. x towards the cabin, origin on the hinge."""
    n, y0, y1 = 18, -2.33, -1.68
    X, Z = lambda f: -RUN * f, lambda f: -RISE * f
    for y in (y0, y1):
        P.bar((X(0), y, Z(0) - .10), (X(.965), y, Z(.965) + .02), .055, .25, "bridge_white")
        P.pipe([(X(.02), y, Z(.02) + .95), (X(.95), y, Z(.95) + .95), (X(.985), y, Z(.985) + .78)], .022, "bridge_white", 5)
        P.pipe([(X(.02), y, Z(.02) + .52), (X(.95), y, Z(.95) + .52)], .018, "bridge_white", 5)
        for f in (.03, .34, .65, .94):
            P.pipe([(X(f), y, Z(f) - .05), (X(f), y, Z(f) + .95)], .020, "bridge_white", 5)
        P.tube((X(.97), y - .035, FOOT), (X(.97), y + .035, FOOT), .085, "rubber", 14)
    P.pipe([(X(.97), y0, FOOT), (X(.97), y1, FOOT)], .022, "metal_grey", 6)
    for i in range(1, n):
        f = i / n
        P.box(X(f) - .14, X(f) + .14, y0 + .03, y1 - .03, Z(f) - .035, Z(f), "bridge_tread")
        P.box(X(f) - .145, X(f) - .13, y0 + .03, y1 - .03, Z(f) - .04, Z(f) + .003, "bridge_strip")
    P.pipe([(0, y0 - .03, -.07), (0, y1 + .03, -.07)], .035, "metal_grey", 7)


FOOT = .085 - RISE                                                              # height of the axle of the small wheel of the stairs, from the hinge


def _BAR(P):
    """Service handrails on the roof of the outer tunnel: seen on bridge 2 (2020-21, faintly in Dec 2025) and 3 (about 2025), not on bridge 1 (Dec 2025 and Dec 2026).
    The air conditioner that stood between them on bridge 2 in 2020-21 is no longer there on the photo of Dec 2025."""
    top = 2.74
    for y in (-.98, .98):
        rail(P, LIFT - 1.70, LIFT + .70, y, top)
        rail(P, LIFT - 3.90, LIFT - 1.76, y, top)


def _CUBE(P):
    """Dark cube on the roof of the inner tunnel (bridges 2, 3 and 4 in the photo from the tower)."""
    P.box(2.78, 3.24, -.60, -.14, 2.58, 3.02, "bridge_rim")
    P.box(2.76, 3.26, -.62, -.12, 3.02, 3.05, "bridge_strip")


def _CAM(P):
    """Small white camera in the same place (bridge 1)."""
    P.box(2.86, 2.92, .60, .66, 2.58, 2.78, "bridge_white")
    P.box(2.74, 3.06, .56, .70, 2.78, 2.92, "bridge_white")
    P.box(3.06, 3.07, .58, .68, 2.80, 2.90, "black")


def build():
    from aptkit import mesh
    sys.path.insert(0, os.path.join(HERE, "buildings"))
    for p in PIECES:
        m = mesh.Mesh("Puente_" + p, MODEL)
        P = Piece(m, p)
        _number(P, p[1]) if p[0] == "N" else globals()["_" + p](P)
        m.done(30)


# ================================================================================== kinematics
# gate: axis of the stand (u); parked pose: angle of the tunnel, distance from the rotunda to the axis of the cabin, height of the floor of the cabin, angle of the cabin from the tunnel.
# Angles and lengths of 2, 4 and 5 read on the satellite picture of 2026; 1 and 3, docked there, on the photo from the tower (Dec 2025). All the cabins point to a bearing of about 117 degrees.
AXIS = {1: 32.2, 2: 73.0, 3: 115.0, 4: 156.8, 5: 211.9}
PARKED = {1: (-14.5, 18.20, 3.46, 88.5), 2: (11.2, 18.04, 3.46, 62.8), 3: (21.5, 18.20, 3.46, 52.5), 4: (7.9, 18.27, 3.46, 66.1), 5: (6.1, 17.80, 3.46, 67.9)}
RETREAT = 1.5                                                                   # the last manoeuvre is a straight approach of a metre and a half
REACH = 23.9                                                                    # beyond this distance the third section comes out


def shape(L, zc):
    """Slope of the tunnel (radians) and distance along it to the axis of the cabin, so that the floor of the outer tunnel meets the floor of the cabin."""
    w = FLOOR - zc
    b = math.asin(-STEP / math.hypot(L, w)) - math.atan2(w, L)
    return b, L * math.cos(b) - w * math.sin(b)


def parts(pose):
    """What every piece needs for a pose (alfa, L, zc, gamma, bellows)."""
    al, L, zc, ga, fu = pose
    b, k = shape(L, zc)
    c, s = math.cos(b), math.sin(b)
    kc = k + LIFT
    h = (WHEEL - FLOOR - kc * s) / c
    kh, hh = k + HINGE, STEP - .02
    zh, a, d = FLOOR + kh * s + hh * c, .97 * RUN, -FOOT
    return dict(al=al, be=math.degrees(b), k=k, x1=max(0.0, k - REACH), L=L, zc=zc, ga=ga, fu=fu, xw=kc * c - h * s, xe=kh * c - hh * s, ze=zh,
                te=math.degrees(math.asin((zh - .085) / math.hypot(a, d)) - math.atan2(d, a)))


def docked(n, v, contact, sill, back=0.0):
    """Pose with the bumper at the door: v of the door, contact = from the axis of the aircraft to its side at the door, sill = height of the door."""
    (u0, v0), _, _ = BRIDGES[n]
    dy, dx = AXIS[n] - contact - FRONT - back - u0, v - v0
    al = math.degrees(math.atan2(dy, dx))
    return al, math.hypot(dx, dy), sill - .03, 90 - al


def manoeuvre(n, v, contact, sill):
    """Keys (N1, pose): 0-2.5 docked, 4 bellows back, 8 a metre and a half away, 14 and more parked. Intermediate keys keep the wheels on the ground."""
    a, b, c = docked(n, v, contact, sill), docked(n, v, contact, sill, RETREAT), PARKED[n]
    mix = lambda p, q, f: tuple(x + (y - x) * f for x, y in zip(p, q))
    keys = [(0, (*a, 0.0)), (2.5, (*a, 0.0)), (4, (*a, BACK)), (6, (*docked(n, v, contact, sill, RETREAT / 2), BACK)), (8, (*b, BACK))]
    keys += [(8 + 6 * f, (*mix(b, c, f), BACK + (FREE - BACK) * f)) for f in (.25, .5, .75)]
    return keys + [(14, (*c, FREE)), (100, (*c, FREE))]


# ================================================================================== when and where it docks
N1, BRAKE, PSI = "sim/flightmodel/engine/ENGN_N1_[0]", "sim/flightmodel/controls/parkbrake", "sim/flightmodel/position/psi"
LAT, LON = "sim/flightmodel/position/latitude", "sim/flightmodel/position/longitude"
NOSE, KIND = "sim/flightmodel/parts/tire_z_no_deflection[0]", "sim/aircraft/prop/acf_en_type[0]"
# Classes by the distance from the nose wheel to the centre of gravity (negative: ahead). Borders, value of the usual aircraft, door 1L behind the nose wheel, height of its sill, half width there.
# From published dimensions remembered, not checked against a manual: supposed (see research/evidence.md)
CLASSES = [(-21.8, -19.6, -20.7, 0.0, 2.45, 1.55, "MD-80"), (-17.6, -16.5, -17.05, 0.0, 3.85, 1.72, "757-200"), (-16.5, -15.1, -15.8, .15, 3.38, 1.80, "A321, 737-900"),
           (-15.1, -14.05, -14.5, 1.0, 2.70, 1.72, "737-800"), (-14.05, -13.3, -13.7, .5, 2.75, 1.45, "E195"), (-13.3, -12.4, -12.85, .5, 2.75, 1.45, "E190"),
           (-12.4, -11.9, -12.15, .15, 3.35, 1.78, "A320 with its weight aft"), (-11.9, -10.95, -11.4, .15, 3.38, 1.80, "A320, 737-700"), (-10.95, -10.2, -10.55, .5, 2.75, 1.45, "E175"),
           (-10.2, -9.0, -9.75, .15, 3.30, 1.76, "A319, E170")]
V_START = -44.3                                                                 # nose wheel at the ramp start; the other painted bar is at -38.2
STEP_LAT, STEP_LON = 2.0 ** -21, 2.0 ** -17                                     # latitude and longitude arrive in single precision: steps of 5.3 cm and 0.84 m here
CELL, CELLS = 19, range(-7, 3)                                                  # a cell of 19 steps is a metre along the stand; from 2.5 m past the first bar to 1.5 m past the second one
SIDE, TURN = 1.5, 7.0                                                           # how far from the painted axis, metres and degrees
BIG = 1e6
OUT = lambda d, a, b: [(d, -BIG, a), (d, b, BIG)]                               # outside a range


def next32(x):
    import numpy as np
    return float(np.nextafter(np.float32(x), np.float32(np.inf)))


def where(ap):
    """(u, v) -> latitude, longitude as the simulator sees them."""
    def ll(u, v):
        lon, lat = ap.frame.lonlat(*F(u, v), sim=True)
        return lat, lon
    return ll


def groups(n, ll):
    """[(ranges that show it, or none; ranges that hide it; keys, or None when parked)]: exactly one is drawn."""
    axis, G = AXIS[n], []
    base = [(BRAKE, -BIG, .5), *OUT(PSI, STAND - TURN, STAND + TURN), (KIND, 1.5, 2.5), (KIND, 7.5, 8.5)]
    limits = [(a, next32(b)) for a, b, *_ in CLASSES]                           # a class: not (z <= a) and not (z >= b')
    hole, last = [], -BIG
    for a, b in limits:
        if a >= last:
            hole.append((NOSE, last, a))
        last = b
    G.append((base, [], None))                                                  # without brake, turned or with propellers
    G.append((hole + [(NOSE, last, BIG)], base, None))                          # an aircraft of another size
    zero = (-.001, .001)                                                        # if the simulator did not give the position: brake, heading and size are enough
    G.append(([(NOSE, next32(a), b) for a, b, *_ in CLASSES], base + OUT(LAT, *zero), manoeuvre(n, V_START + .15, 1.80, 3.38)))
    for (_, _, z, dv, sill, half, _), (lo, hi) in zip(CLASSES, limits):
        mine = base + OUT(NOSE, lo, hi)
        lat = lambda v: ll(axis, v - z)[0]                                      # the centre of gravity is behind the nose wheel, towards +v
        per = (lat(V_START + 1) - lat(V_START)) / STEP_LAT                      # steps per metre of v; negative, +v goes south
        first = lat(V_START) / STEP_LAT - (CELL - 1) / 2                        # the ramp start falls in the middle of cell 0
        cells = [(round(first) + c * CELL, V_START + c * CELL / per) for c in CELLS]                       # steps j .. j + CELL - 1, v of their middle
        edge = lambda j, k: ((j - .505) * STEP_LAT, (k + CELL - 1 + .505) * STEP_LAT)          # .505: in single precision the limit falls on the step outside
        south, north = edge(cells[0][0], cells[-1][0])
        G.append(([(LAT, -BIG, zero[0]), (LAT, zero[1], south), (LAT, north, BIG)], mine, None))           # too far or too near
        for block in (cells[:3], cells[3:7], cells[7:]):                        # the axis is oblique to the meridians: the window of longitude follows it in three blocks
            mid = (block[0][1] + block[-1][1]) / 2
            c, d = ll(axis, mid - z)[1], abs(ll(axis + 1, mid - z)[1] - ll(axis, mid - z)[1]) * SIDE
            window = OUT(LON, (round((c - d) / STEP_LON) - .505) * STEP_LON, (round((c + d) / STEP_LON) + .505) * STEP_LON)
            G.append((window, mine + OUT(LAT, *edge(block[0][0], block[-1][0])), None))                    # too far from the axis
            for j, v in block:
                G.append(([], mine + OUT(LAT, *edge(j, j)) + window, manoeuvre(n, v + dv, half, sill)))
    return G


# ================================================================================== OBJ8
def number(v):
    return f"{v:.0f}" if abs(v) >= 1e5 else f"{v:.12f}".rstrip("0").rstrip(".")


def animate(G, TR, out, n):
    """Writes the groups. TR: piece -> (first index, count)."""
    draw = lambda *names: [f"TRIS {TR[p][0]} {TR[p][1]}" for p in names if p in TR]
    top = ("CAM",) if n == 1 else ("CUBE",)
    roof = () if n == 1 else ("BAR",)
    for show, hide, keys in G:
        L = ["ANIM_begin"]
        if show:
            L += [f"ANIM_hide -1000000 1000000 {show[0][0]}"] + [f"ANIM_show {number(a)} {number(b)} {d}" for d, a, b in show]
        L += [f"ANIM_hide {number(a)} {number(b)} {d}" for d, a, b in hide]
        Q = [(k, parts(p)) for k, p in keys or [(0, (*PARKED[n], FREE))]]

        def turn(e, axis):
            if not keys:
                return [f"ANIM_rotate {axis} {Q[0][1][e]:.4f} {Q[0][1][e]:.4f} 0 1 {BRAKE}"]
            return [f"ANIM_rotate_begin {axis} {N1}"] + [f"ANIM_rotate_key {k:g} {q[e]:.4f}" for k, q in Q] + ["ANIM_rotate_end"]

        def move(f):
            row = lambda q: " ".join(f"{x:.4f}" for x in f(q))
            if not keys:
                return [f"ANIM_trans {row(Q[0][1])} {row(Q[0][1])} 0 1 {BRAKE}"]
            return [f"ANIM_trans_begin {N1}"] + [f"ANIM_trans_key {k:g} {row(q)}" for k, q in Q] + ["ANIM_trans_end"]

        L += turn("al", "0 1 0")
        L += ["ANIM_begin", f"ANIM_trans 0 {FLOOR:g} 0 0 {FLOOR:g} 0 0 1 {BRAKE}", *turn("be", "0 0 1"), *draw("T1", *top)]
        if any(q["x1"] > 0 for _, q in Q):
            L += ["ANIM_begin", *move(lambda q: (q["x1"], 0, 0)), *draw("T1X"), "ANIM_end"]
        L += ["ANIM_begin", *move(lambda q: (q["k"], 0, 0)), *draw("T2", *roof), "ANIM_end", "ANIM_end"]
        L += ["ANIM_begin", *move(lambda q: (q["L"], q["zc"], 0)), *turn("ga", "0 1 0"), *draw("CAB", f"N{n}"),
              "ANIM_begin", *move(lambda q: (q["fu"], 0, 0)), *draw("FUE"), "ANIM_end", "ANIM_end"]
        L += ["ANIM_begin", *move(lambda q: (q["xw"], WHEEL, 0)), *turn("be", "0 0 1"), *draw("RUE"), "ANIM_end"]
        L += ["ANIM_begin", *move(lambda q: (q["xe"], q["ze"], 0)), *turn("te", "0 0 1"), *draw("ESC"), "ANIM_end", "ANIM_end"]
        out.write("\n".join(L) + "\n")


def toolkit():
    sys.path.insert(0, os.path.abspath(ARGS[0]))
    from aptkit import config
    return config.load(ARGS[1])


def bake(quick):
    """Blender: models the pieces, bakes day and night into build/baked/OBJ_PuenteMovil*."""
    ap = toolkit()
    from types import SimpleNamespace
    from aptkit import bake as day
    from aptkit import materials, mesh, night
    materials.load(ap)
    mesh.setup(ap)
    build()
    o = SimpleNamespace(size=1024 if quick else 0, density=0 if quick else 56, quick=quick, samples=8 if quick else 48, force=True)
    day.geometry(ap, MODEL, o)
    device = day.use_device("auto")
    day.textures(ap, MODEL, o, device)
    night.night(ap, MODEL, SimpleNamespace(ref=0, windows=0, samples=24 if quick else 192, device="auto"))


def pieces_of(z, k):
    """Level k of the bake divided into pieces, each one back at its own origin: {piece: (P, N, UV, F)}."""
    import numpy as np
    P, N, U, T = z[f"P{k}"], z[f"N{k}"], z[f"UV{k}"], z[f"F{k}"]
    band, out = np.round(P[:, 1] / 24.0).astype(int), {}
    for i, p in enumerate(PIECES):
        f = T[band[T[:, 0]] == i]
        if len(f):
            used, new = np.unique(f, return_inverse=True)
            assert (band[used] == i).all(), p
            out[p] = P[used] - (SITE[p][0], SITE[p][1], LIFTED[p]), N[used], U[used], new.reshape(-1, 3)
    return out


# the tunnels have their lamps on when it gets dark (video of 22 Dec 2026, at dusk: the glass of the inner tunnel and the side windows of the cabin shine): height of the glass and its colour at the top
# The tunnels were (84, 106, 90) and (44, 57, 50) in 1.1.0, as measured at dusk: on a capture of the owner in full night they looked switched off. Same hue, about twice as bright
GLOW = {"T1": (.28, 2.30, (136, 168, 144)), "T1X": (.32, 2.26, (136, 168, 144)), "T2": (.18, 2.32, (96, 122, 106)), "CAB": (1.02, 1.82, (226, 210, 168))}
GLASS = ((34, 50, 55), (46, 66, 68))                                             # bridge_glass and bridge_glass_in, as they come out of the bake


def glow(lit, albedo, pieces):
    """Night texture with the light that comes out through the glass, stronger near the ceiling. Finds the triangles of the glass by their colour in the day texture."""
    import numpy as np
    out, (h, w) = np.array(lit, float), albedo.shape[:2]
    for p, (z0, z1, colour) in GLOW.items():
        P, _, U, T = pieces[p]
        xy = np.c_[U[:, 0] * w, (1 - U[:, 1]) * h]
        for t in T:
            c = xy[t].mean(0).astype(int).clip(0, (w - 1, h - 1))
            if min(np.abs(albedo[c[1], c[0], :3].astype(float) - g).max() for g in GLASS) > 14:
                continue
            (x0, y0), (x1, y1) = np.floor(xy[t].min(0)).astype(int) - 1, np.ceil(xy[t].max(0)).astype(int) + 1
            X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h)))
            A = np.linalg.inv(np.c_[xy[t], np.ones(3)].T)
            b = np.stack([X + .5, Y + .5, np.ones(X.shape)], -1) @ A.T
            inside = (b > -.02).all(-1)
            f = .30 + .70 * ((b @ P[t, 2] - z0) / (z1 - z0)).clip(0, 1) ** 1.4
            spot = out[Y[inside], X[inside], :3]
            out[Y[inside], X[inside], :3] = np.maximum(spot, f[inside][:, None] * colour)
    return out.round().astype(np.uint8)


def write():
    """The five objects and their shared textures, into objects/xplane/."""
    import numpy as np
    ap = toolkit()
    from aptkit import obj8, png
    folder = os.path.join(HERE, "objects", "xplane")
    os.makedirs(folder, exist_ok=True)
    pic = lambda e: png.read(ap.out("baked", MODEL + e))
    orm = pic("_orm.png")
    png.write(os.path.join(folder, TEXTURE + ".png"), obj8.albedo_with_occlusion(pic("_albedo.png"), orm[..., 0]))
    png.write(os.path.join(folder, TEXTURE + "_NML.png"), obj8.normal_metalness(pic("_normal.png"), orm))
    z = np.load(ap.out("baked", MODEL + ".npz"), allow_pickle=True)
    near, far = pieces_of(z, 0), {**pieces_of(z, 1), **{p: q for p, q in pieces_of(z, 2).items() if p in ("CAB", "FUE")}}     # the coarser level would drop the lift columns
    png.write(os.path.join(folder, TEXTURE + "_LIT.png"), obj8.lit_for_xp11(glow(pic("_lit.png"), pic("_albedo.png"), near)))
    ll = where(ap)
    for n in BRIDGES:
        names = ["T1", "T1X", "T2", "CAB", "FUE", "RUE", "ESC", *(["CAM"] if n == 1 else ["CUBE", "BAR"]), f"N{n}"]
        V, I, LOD, nv, ni = [], [], [], 0, 0
        for X, skip in ((near, ()), (far, ("T1X", "CAM", "CUBE", "BAR"))):
            TR = {}
            for p in names:
                if p in X and p not in skip:
                    P, N, U, T = X[p]
                    V.append(np.concatenate([P[:, [0, 2, 1]] * (1, 1, -1), N[:, [0, 2, 1]] * (1, 1, -1), U], 1))
                    I.append((T[:, ::-1] + nv).ravel())
                    TR[p] = ni, T.size
                    nv, ni = nv + len(P), ni + T.size
            LOD.append(TR)
        V, I = np.concatenate(V) + 0.0, np.concatenate(I).tolist()
        G = groups(n, ll)
        path = os.path.join(folder, f"{TEXTURE}_{n}.obj")
        with open(path, "w", encoding="utf-8", newline="\n") as o:
            o.write(f"I\n800\nOBJ\n\nTEXTURE {TEXTURE}.png\nTEXTURE_LIT {TEXTURE}_LIT.png\nTEXTURE_NORMAL {TEXTURE}_NML.png\nNORMAL_METALNESS\nGLOBAL_specular 1.0\n\nPOINT_COUNTS {len(V)} 0 0 {len(I)}\n\n")
            o.writelines("VT %.4f %.4f %.4f %.4f %.4f %.4f %.6f %.6f\n" % tuple(r) for r in V.tolist())
            whole = len(I) // 10 * 10
            o.writelines("IDX10 " + " ".join(map(str, I[i:i + 10])) + "\n" for i in range(0, whole, 10))
            o.writelines(f"IDX {i}\n" for i in I[whole:])
            o.write(f"\nATTR_LOD 0 {NEAR:g}\n")
            animate(G, LOD[0], o, n)
            o.write(f"ATTR_LOD {NEAR:g} {FAR:g}\n")
            animate([([], [], None)], LOD[1], o, n)                             # far away: parked, always
        drawn = lambda TR: sum(c for p, (_, c) in TR.items() if p != "T1X") // 3
        print(f"{os.path.basename(path)}: {drawn(LOD[0])} triangles near, {drawn(LOD[1])} far, {len(G)} groups, {os.path.getsize(path) // 1024} KB")




# ================================================================================== what the simulator would draw
class Drawn:
    """Reads an animated OBJ from the disk, so the tests see the file and not the program that wrote it. Data are taken in single precision, as X-Plane does."""

    def __init__(self, path):
        import numpy as np
        self.path, self.head, V, I, self.lods, depth = path, {}, [], [], [], 0
        for line in open(path, encoding="utf-8"):
            w = line.split()
            if not w:
                continue
            if w[0] == "VT":
                V.append(tuple(map(float, w[1:])))
            elif w[0] in ("IDX", "IDX10"):
                I += map(int, w[1:])
            elif w[0] == "ATTR_LOD":
                self.lods.append((float(w[1]), float(w[2]), []))
            elif self.lods:
                if w[0] == "ANIM_begin":
                    if not depth:
                        self.lods[-1][2].append([])
                    depth += 1
                self.lods[-1][2][-1].append([w[0]] + [q if q[0].isalpha() else float(q) for q in w[1:]])
                depth -= w[0] == "ANIM_end"
            else:
                self.head.setdefault(w[0], w[1:])
        assert depth == 0
        self.V, self.I = np.array(V), np.array(I)

    def visible(self, D, lod=0):
        """D: dataref -> array of values, one per case. For each group, in which cases it is drawn."""
        import numpy as np
        D = {k: np.asarray(v, np.float32) for k, v in D.items()}
        many = max(len(v) for v in D.values())
        out = np.ones((len(self.lods[lod][2]), many), bool)
        for g, commands in enumerate(self.lods[lod][2]):
            assert not any(c[0] in ("ANIM_hide", "ANIM_show") for c in commands[1 + sum(c[0] in ("ANIM_hide", "ANIM_show") for c in commands):])
            for c in commands:
                if c[0] in ("ANIM_hide", "ANIM_show"):
                    x = D.get(c[3], np.zeros(many, np.float32))
                    inside = (np.float32(c[1]) <= x) & (x <= np.float32(c[2]))
                    out[g] = out[g] & ~inside if c[0] == "ANIM_hide" else out[g] | inside
        return out

    def pieces(self, g, D, lod=0):
        """[(first index, count, 4x4 matrix)] of a group for one case."""
        import numpy as np

        def turn(e, a):
            x, y, z = e
            a = math.radians(a)
            c, s = math.cos(a), math.sin(a)
            Q = np.eye(4)
            Q[:3, :3] = [[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                         [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]]
            return Q

        def move(v):
            Q = np.eye(4)
            Q[:3, 3] = v
            return Q

        def between(K, v):
            i = min(max(sum(k[0] <= v for k in K) - 1, 0), len(K) - 2)
            a, b = K[i], K[i + 1]
            return [x + (y - x) * (v - a[0]) / (b[0] - a[0]) for x, y in zip(a[1:], b[1:])]

        val = lambda d: float(np.float32(D.get(d, 0.0)))
        M, stack, out, key = np.eye(4), [], [], None
        for c in self.lods[lod][2][g]:
            if c[0] == "ANIM_begin":
                stack.append(M)
            elif c[0] == "ANIM_end":
                M = stack.pop()
            elif c[0] == "ANIM_rotate":
                M = M @ turn(c[1:4], c[4] + (c[5] - c[4]) * (val(c[8]) - c[6]) / (c[7] - c[6]))
            elif c[0] == "ANIM_trans":
                M = M @ move([c[1 + i] + (c[4 + i] - c[1 + i]) * (val(c[9]) - c[7]) / (c[8] - c[7]) for i in range(3)])
            elif c[0] in ("ANIM_rotate_begin", "ANIM_trans_begin"):
                key = [c[1:-1], c[-1], []]
            elif c[0] in ("ANIM_rotate_key", "ANIM_trans_key"):
                key[2].append(c[1:])
            elif c[0] == "ANIM_rotate_end":
                M = M @ turn(key[0], between(key[2], val(key[1]))[0])
            elif c[0] == "ANIM_trans_end":
                M = M @ move(between(key[2], val(key[1])))
            elif c[0] == "TRIS":
                out.append((int(c[1]), int(c[2]), M))
        return out


def aircraft(n, ll, z=-11.4, v=V_START, side=0.0, turn=0.0, n1=0.0, brake=1.0, kind=5.0):
    """What the simulator gives for an aircraft with its nose wheel at v, `side` metres off the axis of the stand (positive to its right) and turned a few degrees."""
    a = math.radians(turn)
    la, lo = ll(AXIS[n] + side + z * math.sin(a), v - z * math.cos(a))
    return {N1: n1, BRAKE: brake, PSI: STAND + turn, LAT: la, LON: lo, NOSE: z, KIND: kind}


def test(stops):
    """The five objects of objects/xplane with the interpreter: groups, reach, contact, ground."""
    import numpy as np
    ap = toolkit()
    ll, rng, bad = where(ap), np.random.default_rng(7), 0
    CAB_AT, FUE_AT = -5, -3                                                      # animate() draws CAB, number, FUE, RUE, ESC at the end of each group

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(("OK    " if ok else "FAIL  ") + text)

    for n in BRIDGES:
        ob = Drawn(os.path.join(HERE, "objects", "xplane", f"{TEXTURE}_{n}.obj"))
        # 1. one bridge and only one, whatever the data
        m = stops
        z = np.where(rng.random(m) < .7, rng.uniform(-23, -7, m), rng.choice([q for c in CLASSES for q in (c[0], c[1], next32(c[0]), next32(c[1]), c[2])], m))
        v, side, turn = rng.uniform(-52, -30, m), rng.normal(0, 1.2, m), np.where(rng.random(m) < .8, rng.normal(0, 3, m), rng.uniform(-180, 180, m))
        a = np.radians(turn)
        la, lo = ll(AXIS[n] + side + z * np.sin(a), v - z * np.cos(a))
        lost = rng.random(m) < .02
        D = {N1: rng.uniform(0, 105, m), BRAKE: rng.choice([0, 0, .3, .7, 1, 1, 1, 1, 1, 1], m), PSI: STAND + turn, LAT: np.where(lost, 0, la), LON: np.where(lost, 0, lo), NOSE: z,
             KIND: rng.choice([0, 1, 2, 4, 5, 5, 5, 5, 5, 8], m)}
        S = ob.visible(D)
        moving = np.array([any(c[0] == "ANIM_rotate_begin" for c in g) for g in ob.lods[0][2]])
        served = S[moving].any(0)
        z32 = np.asarray(z, np.float32)
        size = np.any([(z32 > np.float32(c[0])) & (z32 <= np.float32(c[1])) for c in CLASSES], 0)
        ready = lambda e: (D[BRAKE] > .5) & (np.abs(turn) < TURN + e) & ~np.isin(D[KIND], (2, 8)) & size
        off = side + z * np.sin(a)                                              # of the centre of gravity
        inside = ready(-.01) & (np.abs(off) < 1.0) & (v > -45.4) & (v < -38.0) & ~lost
        outside = ~ready(.01) | (~lost & ((np.abs(off) > 2.7) | (v < -48.5) | (v > -35.0)))
        say((S.sum(0) == 1).all(), f"bridge {n}: {m} random stops, always one bridge drawn ({S.shape[0]} groups); it docks in {served.sum()}")
        say(served[inside].all() and not served[outside].any(), f"bridge {n}: it docks in the {inside.sum()} good stops and in none of the {outside.sum()} bad ones")
        # 2. every position where it docks, along the whole manoeuvre
        base, order = {}, None
        gap, along, step, low, high, clear, wall, near, kmax, al = [], [], [], [], [], 9.0, 9.0, 9.0, 0.0, []
        (u0, v0), wall_v, _ = BRIDGES[n]
        for lo_z, hi_z, z, dv, sill, half, name in CLASSES:
            for c in CELLS:
                v = V_START - c * CELL * STEP_LAT * 111320 / .9827
                D = aircraft(n, ll, z, v)
                g = np.nonzero(ob.visible({k: [x] for k, x in D.items()})[:, 0])[0]
                assert len(g) == 1 and moving[g[0]], (n, name, v)
                for n1 in (0, 2, 3.2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 30):
                    D[N1] = n1
                    T = [t for t in ob.pieces(g[0], D)]
                    for k, (first, count, M) in enumerate(T):
                        if first not in base:
                            q = ob.V[np.unique(ob.I[first:first + count]), :3]
                            base[first] = np.c_[q, np.ones(len(q))]
                        q = base[first] @ M[:3].T                               # x = +v, y up, z = -(+u)
                        q = np.c_[u0 - q[:, 2], v0 + q[:, 0], q[:, 1]]
                        base[first, "at"] = q
                    # the bumper of the cabin and the door
                    p = T[CAB_AT][2] @ np.array([FRONT, 0, 0, 1.0])
                    pu, pv, pz = u0 - p[2], v0 + p[0], p[1]
                    if n1 == 0:
                        gap.append(AXIS[n] - half - pu)
                        along.append(pv - (v + dv))
                        step.append(sill - pz)
                        al.append(math.degrees(math.atan2(pu - FRONT - u0, pv - v0)))
                    Q = [base[first, "at"] for first, _, _ in T]
                    low.append(min(q[:, 2].min() for q in Q))
                    hard = np.concatenate([q for i, q in enumerate(Q) if i != len(Q) + FUE_AT])
                    body = np.hypot(hard[:, 0] - AXIS[n], hard[:, 2] - sill - .8) - math.hypot(half, .8)            # round, through the point of contact
                    on = hard[:, 1] > v - 5.3
                    clear = min(clear, body[on].min() if on.any() else 9)
                    wall = min(wall, (hard[:, 1] - wall_v).min())
        say(max(map(abs, gap)) < .12, f"bridge {n}: bumper {min(gap):+.3f} .. {max(gap):+.3f} m from the side of the aircraft, {min(along):+.2f} .. {max(along):+.2f} m along from the door, floor {min(step):+.3f} .. {max(step):+.3f} under the sill")
        say(clear > -.02, f"bridge {n}: nearest approach of the hard parts to the body of the aircraft {clear:.2f} m; to the wall of the pier {wall:.2f} m")
        say(min(low) > -.03 and max(low) < .03, f"bridge {n}: lowest point between {min(low):+.3f} and {max(low):+.3f} m over the apron")
        print(f"      angles when docked {min(al):.1f} .. {max(al):.1f}")
    return bad


def at(keys, n1):
    """Values of every piece between two keys, as the simulator interpolates them."""
    Q = [(k, parts(p)) for k, p in keys]
    i = min(max(sum(k <= n1 for k, _ in Q) - 1, 0), len(Q) - 2)
    (a, p), (b, q) = Q[i], Q[i + 1]
    return {e: p[e] + (q[e] - p[e]) * (n1 - a) / (b - a) for e in p}


def stand_up(shown):
    """Blender, scene open and pieces built: copies the pieces to their place. shown: {bridge: values of at() or parts()}. For the renders of the checks."""
    import bpy
    from mathutils import Matrix, Vector
    root = bpy.data.objects["AIRPORT_ROOT"].matrix_world
    home = bpy.data.collections.new("Puentes_puestos")
    bpy.context.scene.collection.children.link(home)
    turn, move = lambda a, e: Matrix.Rotation(math.radians(a), 4, e), lambda *v: Matrix.Translation(Vector(v))
    for n, q in shown.items():
        (u0, v0), _, _ = BRIDGES[n]
        t, s = F(u0, v0)
        M = root @ Matrix(((V[0], U[0], 0, t), (V[1], U[1], 0, s), (0, 0, 1, 0), (0, 0, 0, 1))) @ turn(q["al"], "Z")
        floor, cab = M @ move(0, 0, FLOOR) @ turn(-q["be"], "Y"), M @ move(q["L"], 0, q["zc"]) @ turn(q["ga"], "Z")
        W = {"T1": floor, "CAM" if n == 1 else "CUBE": floor, "T2": floor @ move(q["k"], 0, 0), "CAM" if n == 1 else "BAR": floor @ move(0 if n == 1 else q["k"], 0, 0), "CAB": cab, f"N{n}": cab, "FUE": cab @ move(q["fu"], 0, 0),
             "RUE": M @ move(q["xw"], 0, WHEEL) @ turn(-q["be"], "Y"), "ESC": M @ move(q["xe"], 0, q["ze"]) @ turn(-q["te"], "Y")}
        if q["x1"] > 0:
            W["T1X"] = floor @ move(q["x1"], 0, 0)
        for p, m in W.items():
            for o in [o for o in bpy.data.collections[MODEL].all_objects if o.name.split(".")[0] == "Puente_" + p]:
                c = o.copy()
                home.objects.link(c)
                c.parent = None
                c.matrix_world = m @ move(-SITE[p][0], -SITE[p][1], -LIFTED[p]) @ o.matrix_world


def main():
    mode = ARGS[2]
    if mode == "bake":
        bake("--quick" in ARGS)
    elif mode == "write":
        write()
    elif mode == "test":
        raise SystemExit(1 if test(int(ARGS[3]) if len(ARGS) > 3 else 30000) else 0)


ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if __name__ == "__main__":
    main()
