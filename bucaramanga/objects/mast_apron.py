"""Light mast of the main apron, 21.5 m: tapered tube in seven equal bands, red at both ends, crown of grey floodlights (photo from the tower, December 2025; the bands and the height
are solved with the camera of that photo and with the satellite)."""
import math

from aptkit.mesh import PROTOTYPE, Mesh

TOP, N = 21.5, 7


def build(ap):
    m = Mesh("mast_apron", PROTOTYPE + "mast_apron")
    m.box(-.55, .55, -.55, .55, -.7, .10, "concrete")
    m.tube((0, 0, .08), (0, 0, .14), .42, "metal_grey", 16)
    r, h = (lambda z: .26 - .13 * z / TOP), TOP / N
    for i in range(N):
        m.tube((0, 0, h * i + (.12 if i == 0 else 0)), (0, 0, h * (i + 1)), r(h * i), "mast_red" if i % 2 == 0 else "band_white", 16, r(h * (i + 1)))
    m.tube((0, 0, TOP - .05), (0, 0, TOP + .55), .10, "metal_dark", 12)
    ring = [(.62 * math.cos(a), .62 * math.sin(a), TOP + .18) for a in [k * math.tau / 16 for k in range(17)]]
    m.pipe(ring, .028, "metal_grey", 6)
    for k in range(4):
        a = k * math.tau / 4 + .3
        m.tube((0, 0, TOP + .18), (.62 * math.cos(a), .62 * math.sin(a), TOP + .18), .022, "metal_grey", 6)
    # seven floodlights: five look at the apron (+y), two at the building side
    for a in (90, 52, 128, 14, 166, 250, 290):
        g = math.radians(a)
        dx, dy, tx, ty = math.cos(g), math.sin(g), -math.sin(g), math.cos(g)
        c, k, w, q, z = math.cos(math.radians(32)), math.sin(math.radians(32)), .25, .22, TOP + .40
        put = lambda b, d, u: (dx * (.70 + d * .09 * c + u * q * k) + tx * b * w, dy * (.70 + d * .09 * c + u * q * k) + ty * b * w, z - d * .09 * k + u * q * c)
        f, b_ = [put(b, 1, u) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))], [put(b, -1, u) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        m.face(f[::-1], "pole_grey")
        m.face([put(b * .86, 1.12, u * .84) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))][::-1], "lamp_flood")
        m.face(b_, "pole_grey")
        for j in range(4):
            i = (j + 1) % 4
            m.face([f[j], f[i], b_[i], b_[j]][::-1], "pole_grey")
        m.tube((dx * .60, dy * .60, TOP + .16), (dx * .66, dy * .66, TOP + .36), .022, "metal_dark", 6)
    m.tube((0, 0, TOP + .55), (0, 0, TOP + .74), .055, "lamp_red", 10, .045)
    m.box(-.16, .16, -.42, -.22, 1.1, 1.75, "light_grey")
    m.done(35)
