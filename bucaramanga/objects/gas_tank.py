"""Gas tank of the lawn beside the lane of the taxis: horizontal tank, white over orange, on a slab inside a cage of orange posts with arms (Street View of August 2023; place and size of the tank on the
satellite of December 2026). +y looks to the airport road, where the small gate is. The emblem of the tank cannot be read: left out."""
import math

from aptkit.mesh import PROTOTYPE, Mesh

X, Y, FLOOR, TALL = 2.0, 4.4, .24, 2.05                                                             # half sizes of the slab, its top and the height of the posts over it


def build(ap):
    m = Mesh("gas_tank", PROTOTYPE + "gas_tank")
    m.box(-X, X, -Y, Y, -1.0, FLOOR, "concrete_old", "concrete_old")
    # tank: 4.4 m long, 1.12 m thick, on two concrete saddles
    r, half, yc, zc = .56, 1.72, -.9, FLOOR + .28 + .56
    n, rows = 20, [(half + .48, .0), (half + .44, .22), (half + .32, .40), (half + .16, .51), (half, r)]
    rows = [(-a, b) for a, b in rows] + [(a, b) for a, b in rows[::-1]]
    for (y0, r0), (y1, r1) in zip(rows, rows[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            q = [(r0 * math.cos(a), yc + y0, zc + r0 * math.sin(a)), (r0 * math.cos(b), yc + y0, zc + r0 * math.sin(b)), (r1 * math.cos(b), yc + y1, zc + r1 * math.sin(b)), (r1 * math.cos(a), yc + y1, zc + r1 * math.sin(a))]
            q = q[1:] if r0 < .01 else q[:3] if r1 < .01 else q
            m.face(q[::-1], "tin_white" if math.sin((a + b) / 2) > -.25 else "water_orange")
    for y in (yc - 1.15, yc + 1.15):
        m.box(-.42, .42, y - .13, y + .13, FLOOR, FLOOR + .36, "concrete")
    m.tube((0, yc + .5, zc + r - .03), (0, yc + .5, zc + r + .12), .16, "metal_grey", 12)
    m.tube((.0, yc - .6, zc + r - .03), (.0, yc - .6, zc + r + .20), .035, "metal_grey", 8)
    m.pipe([(0, yc - .6, zc + r + .16), (.30, yc - .6, zc + r + .16), (.62, yc - .6, zc + .3), (.62, yc - .6, FLOOR + .1)], .022, "gate_yellow", 6)

    def post(x, y, ox, oy, w=.032):
        m.box(x - w, x + w, y - w, y + w, FLOOR - .02, FLOOR + TALL, "pole_orange", "pole_orange")
        k = .33 / math.hypot(ox, oy)
        m.tube((x, y, FLOOR + TALL - .03), (x + ox * k, y + oy * k, FLOOR + TALL + .33), .02, "ink_black", 6)

    e = .10
    long = [-Y + e + (2 * Y - 2 * e) * i / 4 for i in range(5)]
    for x, o in ((-X + e, -1), (X - e, 1)):
        for i, y in enumerate(long):
            post(x, y, o, (-1 if i == 0 else 1 if i == 4 else 0), .05 if i in (0, 4) else .032)
        for y, s in ((long[0], 1), (long[4], -1)):                                                    # braces of the corners
            m.tube((x, y, FLOOR + 1.75), (x, y + s * 1.35, FLOOR + .05), .024, "pole_orange", 6)
        for z in (.12, 1.95):
            m.tube((x, long[0], FLOOR + z), (x, long[4], FLOOR + z), .02, "pole_orange", 6)
        for k in (.12, .22, .32):
            m.tube((x + o * k, long[0] - k, FLOOR + TALL + k), (x + o * k, long[4] + k, FLOOR + TALL + k), .006, "metal_grey", 4, caps=False)
    for y, o in ((-Y + e, -1), (Y - e, 1)):
        xs = (0.0,) if o < 0 else (.75, -.85)
        for x in xs:
            post(x, y, 0, o, .05 if o > 0 and x < 0 else .032)
        for z in (.12, 1.95):
            a, b = (-X + e, X - e) if o < 0 else (-.85, X - e)
            m.tube((a, y, FLOOR + z), (b, y, FLOOR + z), .02, "pole_orange", 6)
        for k in (.12, .22, .32):
            m.tube((-X + e - k, y + o * k, FLOOR + TALL + k), (X - e + k, y + o * k, FLOOR + TALL + k), .006, "metal_grey", 4, caps=False)
    m.tube((X - e, Y - e, FLOOR + 1.75), (.75, Y - e, FLOOR + .05), .024, "pole_orange", 6)
    y = Y - e + .02                                                                                   # small gate
    for z in (.10, 1.0, 1.86):
        m.tube((-X + e + .07, y, FLOOR + z), (-.92, y, FLOOR + z), .02, "pole_orange", 6)
    for x in (-X + e + .07, -.92):
        m.tube((x, y, FLOOR + .10), (x, y, FLOOR + 1.86), .02, "pole_orange", 6)
    m.done(35)
