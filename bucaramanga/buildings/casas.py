"""Houses on the hill of the antennas, over the access road (outside the airport): places and roof colours of the satellite of December 2026, heights of the two that show in Street View of August 2023
(+-1.5 m). Their fronts look to the lane behind and are not seen from the airport: the walls are plain.
HOUSES holds the roofs as the satellite shows them; that picture is laid on the ground and leans from there, so every roof goes back by its height over its own ground (LEAN)."""
from aptkit.mesh import Mesh

import common as c

LEAN = (.354, -.221)                                                        # metres of (u, v) per metre of height, measured on the terminal and the tower
HOUSES = [  # outline (u, v), height of the walls, extra height of the side with the ridge, roof, wall
    ([(251.4, -214.6), (258.6, -216.0), (260.2, -207.6), (253.2, -205.8)], 3.0, .7, "oc_zinc", "oc_cream"),
    ([(255.0, -205.2), (259.8, -206.2), (261.2, -199.6), (256.6, -198.6)], 3.0, .6, "oc_red", "oc_cream"),
    ([(255.4, -197.8), (262.0, -199.0), (262.6, -190.4), (257.0, -189.6)], 3.0, .7, "oc_zinc", "oc_cream"),
    ([(257.2, -188.8), (262.8, -189.8), (262.2, -181.6), (258.6, -181.2)], 3.0, .6, "oc_zinc", "oc_cream"),
    ([(249.8, -176.6), (257.8, -176.8), (258.4, -170.0), (250.4, -169.6)], 3.2, .8, "oc_dark", "oc_cream"),
    ([(251.6, -168.2), (258.9, -168.8), (259.0, -159.4), (253.6, -158.8)], 5.2, .0, "oc_deck", "oc_white")]                # 1.8 m narrower than on the picture: the foot of the big tower stands beside it


def build(ap, b):
    m = Mesh(b["name"], b["name"])
    for q, h, up, roof, wall in HOUSES:
        high = h + up / 2
        q = [(u + LEAN[0] * high, v + LEAN[1] * high) for u, v in q]
        g = [c.ground_uv(*p) for p in q]
        z = sum(g) / len(g)
        c.uprism(m, q, min(g) - .9, z + h, wall)
        cu, cv = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        k = lambda p, s: (cu + (p[0] - cu) * s, cv + (p[1] - cv) * s)
        if up:                                                                                       # one plane of sheets, .35 m over the walls all round
            a = [k(p, 1.09) for p in q]
            lo, hi = z + h - .10, z + h + up
            base = [(*c.F(*p), hz) for p, hz in zip(a, (lo, lo, hi, hi))]
            m.hexa(*order(base, .10), roof)
            for i in (1, 2, 3):                                                                      # walls up to the slope
                p0, p1 = q[i], q[(i + 1) % 4]
                h0, h1 = [{0: 0, 1: 0, 2: up, 3: up}[j % 4] for j in (i, i + 1)]
                top = [(*c.F(*p0), z + h), (*c.F(*p1), z + h), (*c.F(*p1), z + h + h1), (*c.F(*p0), z + h + h0)]
                m.double([t for t in top], wall)
        else:                                                                                        # flat roof with a parapet
            c.uprism(m, [k(p, 1.02) for p in q], z + h - .04, z + h + .16, roof, None, True)
            for p0, p1 in zip(q, q[1:] + q[:1]):
                c.uprism(m, [p0, p1, k(p1, .95), k(p0, .95)], z + h + .10, z + h + .95, wall)
    m.done()


def order(base, thick):
    """Lower and upper outline of a sheet, counter-clockwise from above."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(base, base[1:] + base[:1]))
    base = base if area > 0 else base[::-1]
    return [tuple(p) for p in base], [(p[0], p[1], p[2] + thick) for p in base]
