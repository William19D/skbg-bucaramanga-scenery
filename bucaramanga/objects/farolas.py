"""Street lamps of the car park and the avenue, Street View of August 2023: grey pole, orange lower third, one or two long curved arms with flat heads. Used by lamp_*.py."""
import math


def head(m, x, y, z, dx, dy, w=.15, L=.62, mat="pole_grey"):
    """Flat luminaire that starts at (x, y, z) and goes towards (dx, dy)."""
    tx, ty = -dy, dx
    p = lambda a, b, c: (x + dx * a + tx * b, y + dy * a + ty * b, z + c)
    m.hexa([p(0, -w * .6, -.03), p(L, -w, .02), p(L, w, .02), p(0, w * .6, -.03)], [p(0, -w * .45, .07), p(L * .96, -w * .7, .09), p(L * .96, w * .7, .09), p(0, w * .45, .07)], mat)
    q = [p(L * .30, -w * .72, -.012), p(L * .94, -w * .82, .012), p(L * .94, w * .82, .012), p(L * .30, w * .72, -.012)]
    m.face(q[::-1], "lamp_warm")


def lamp(m, height, reach, arms, low="pole_orange", mat="pole_grey", third=.33):
    """arms: directions in degrees seen from above (0 = +x)."""
    knee = height - reach * .92
    m.box(-.24, .24, -.24, .24, -.6, .14, "concrete")
    m.tube((0, 0, .10), (0, 0, height * third), .095, low, 12, .083)
    m.tube((0, 0, height * third), (0, 0, knee), .083, mat, 12, .055)
    for a in arms:
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        arc = [(reach * (1 - math.cos(t)), reach * .92 * math.sin(t)) for t in [k * math.pi / 2 / 7 for k in range(8)]]
        m.pipe([(dx * u, dy * u, knee - .02 + v) for u, v in arc], .034, mat, 8)
        head(m, dx * (reach - .06), dy * (reach - .06), height + .0, dx, dy, mat=mat)
