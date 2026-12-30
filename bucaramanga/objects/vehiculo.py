"""Pieces shared by the vehicles of objects/*.py: bodies lofted through cross sections, wheels, wheel arches, slanted stripes. Local axes: x right, y forward, z up."""
import math


def ring(w0, z0, w1, z1, w2, z2, w3, z3, crown=.03):
    """Cross section, from the left sill over the top to the right sill."""
    return [(-w0, z0), (-w1, z1), (-w2, z2), (-w3, z3), (0, z3 + crown), (w3, z3), (w2, z2), (w1, z1), (w0, z0)]


def loft(m, stations, mat, caps=(True, True)):
    """stations: [(y, ring)] from the back to the front."""
    pts = [[(x, y, z) for x, z in r] for y, r in stations]
    for a, b in zip(pts, pts[1:]):
        for i in range(len(a) - 1):
            m.face([a[i], a[i + 1], b[i + 1], b[i]][::-1], mat)
        m.face([a[0], b[0], b[-1], a[-1]][::-1], "void")
    if caps[0]:
        m.face(pts[0], mat)
    if caps[1]:
        m.face(pts[-1][::-1], mat)


def wheel(m, x, y, r, width, side, spokes=6, hub="hub"):
    """side: +1 right, -1 left; x is the outer face of the tyre."""
    a, b = x - side * width, x
    m.tube((a, y, r), (b, y, r), r, "tyre", 20)
    m.tube((b - side * .01, y, r), (b + side * .004, y, r), r * .64, hub, 20)
    for k in range(spokes):
        t = k * math.tau / spokes
        q = [(b + side * .006, y + r * c * math.cos(t + d), r + r * c * math.sin(t + d)) for c, d in ((.24, -.30), (.55, -.32), (.55, .32), (.24, .30))]
        m.face(q if side < 0 else q[::-1], "void")
    m.tube((b, y, r), (b + side * .012, y, r), r * .13, hub, 10)


def arch(m, x, y, r, zc, side, floor):
    """Dark opening of the wheel on the side of the body, cut at the sill (floor)."""
    p = [(x + side * .003, y + r * math.cos(t), max(floor, zc + r * math.sin(t))) for t in [k * math.pi / 14 - .28 for k in range(17)] if True]
    m.face(p if side > 0 else p[::-1], "void")


def stripes(m, x, side, y0, y1, z0, z1, mat, step=.26, lean=.10, out=.004):
    """Slanted stripes along a side."""
    y = y0
    while y + step * .5 + lean < y1:
        q = [(x + side * out, y, z0), (x + side * out, y + step * .5, z0), (x + side * out, y + step * .5 + lean, z1), (x + side * out, y + lean, z1)]
        m.face(q if side > 0 else q[::-1], mat)
        y += step


def chevrons(m, y, z0, z1, half, mat, n=5, out=.004, front=1):
    """Stripes on a bumper that fall away from the middle."""
    w = half / n
    for s in (-1, 1):
        for i in range(n):
            a, b = i * w, i * w + w * .5
            q = [(s * a, y + front * out, z1), (s * b, y + front * out, z1), (s * min(half, b + w * .45), y + front * out, z0), (s * min(half, a + w * .45), y + front * out, z0)]
            m.face(q if s * front < 0 else q[::-1], mat)
