"""Road signs of the access road, Street View of August 2023: a diamond of .75 m on a post. Used by sign_resalto.py, sign_peatones.py and, smaller, sign_peatones_placa.py."""
import math


def diamond(m, face, R=.53, zc=2.35):
    """R: half of its diagonal; zc: height of its middle."""
    m.tube((0, -.03, -.5), (0, -.03, zc + .57 * R), .028, "metal_grey", 8)
    q = lambda r, y: [(0, y, zc - r), (-r, y, zc), (0, y, zc + r), (r, y, zc)]
    m.face(q(R, .010), "ink_black")
    m.face(q(R - .03, .014), face)
    m.face(q(R, -.002)[::-1], "metal_grey")
    a, b = q(R, .010), q(R, -.002)
    for i in range(4):
        j = (i + 1) % 4
        m.face([a[i], b[i], b[j], a[j]], "metal_grey")


def bump(m):
    """Two humps in black on the diamond."""
    y = .018
    m.face([(.30, y, 2.22), (-.30, y, 2.22), (-.30, y, 2.18), (.30, y, 2.18)][::-1], "ink_black")
    for c in (-.13, .13):
        p = [(c + .12 * math.cos(t), y, 2.22 + .12 * math.sin(t)) for t in [k * math.pi / 10 for k in range(11)]]
        m.face(p[::-1], "ink_black")


def walker(m, R=.53, zc=2.35):
    y, s = .018, R / .53
    at = lambda x, z: (x * s, y, zc + (z - 2.35) * s)
    p = [at(.05 * math.cos(t), 2.62 + .05 * math.sin(t)) for t in [k * math.tau / 12 for k in range(12)]]
    m.face(p[::-1], "ink_black")
    for a, b, w in (((0, 2.56), (.01, 2.33), .055), ((.01, 2.35), (.12, 2.10), .032), ((.01, 2.35), (-.10, 2.10), .032), ((0, 2.52), (.13, 2.40), .022), ((0, 2.52), (-.12, 2.38), .022)):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * w, dx / L * w
        q = [at(a[0] + nx, a[1] + nz), at(b[0] + nx, b[1] + nz), at(b[0] - nx, b[1] - nz), at(a[0] - nx, a[1] - nz)]
        m.face(q, "ink_black")
