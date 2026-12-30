"""Lattice telecommunication towers behind the car park, triangulated on three Street View pictures (August and March 2023; all three agree within 1 m). Used by tower_*.py: square section that narrows upwards,
bands of red and white, dishes, sector panels and obstruction lamps. The kind of bracing and the place of each antenna are simplified."""
import math


def lattice(m, H, w0, w1, tones, dishes=(), panels=(), waist=.72, leg=.055):
    """w0: side at the ground; w1: side at the top, reached at waist * H. tones: one material per band, from the ground. dishes: (z, angle, radius). panels: (z, reach)."""
    side = lambda z: w0 + (w1 - w0) * min(z / (waist * H), 1.0)
    tone = lambda z: tones[min(int(z / H * len(tones)), len(tones) - 1)]
    corner = lambda k, z: (side(z) / 2 * (1 if k in (0, 3) else -1), side(z) / 2 * (1 if k in (0, 1) else -1), z)
    for k in range(4):
        x, y, _ = corner(k, 0)
        m.box(x - .35, x + .35, y - .35, y + .35, -1.0, .18, "concrete_old", "concrete_old")
    zs = [.1]
    while zs[-1] < H - .3:
        zs.append(min(H, zs[-1] + max(1.35, side(zs[-1]) * .92)))
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        mat = tone((a + b) / 2)
        for k in range(4):
            j = (k + 1) % 4
            m.tube(corner(k, a), corner(k, b), leg * (1.0 if a < waist * H else .75), mat, 4, caps=False)
            m.tube(corner(k, b), corner(j, b), leg * .45, mat, 3, caps=False)
            p, q = (k, j) if (i + k) % 2 else (j, k)
            m.tube(corner(p, a), corner(q, b), leg * .5, mat, 3, caps=False)
            if side(a) > 1.7:
                m.tube(corner(q, a), corner(p, b), leg * .5, mat, 3, caps=False)
    for z in sorted({z for z, *_ in dishes} | {z for z, _ in panels} | {H - .25}):                   # frame that carries the antennas
        for k in (0, 1):
            m.tube(corner(k, z), corner(k + 2, z), .03, "metal_grey", 4, caps=False)
    for z, ang, r in dishes:
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d = side(z) / 2 + .35
        m.tube((c * d, s * d, z), (c * (d + r * .55), s * (d + r * .55), z), r, "light_grey", 20)
        m.tube((0, 0, z), (c * (d + .05), s * (d + .05), z), .05, "metal_grey", 5)
    for z, reach in panels:
        for k in range(3):
            a = math.radians(30 + 120 * k)
            c, s = math.cos(a), math.sin(a)
            for off in (-.75, 0, .75):
                x, y = c * reach - s * off, s * reach + c * off
                m.obox((x, y), (c, s), (-s, c), -.05, .09, -.14, .14, z - 1.0, z + 1.0, "light_grey")
                m.tube((x - c * .06, y - s * .06, z - 1.15), (x - c * .06, y - s * .06, z + 1.15), .03, "metal_grey", 5)
            m.tube((c * (reach - .10) - s * .95, s * (reach - .10) + c * .95, z), (c * (reach - .10) + s * .95, s * (reach - .10) - c * .95, z), .03, "metal_grey", 5)
            m.tube((0, 0, z), (c * (reach - .10), s * (reach - .10), z), .035, "metal_grey", 5)
    m.tube((0, 0, H - .4), (0, 0, H + 1.6), .025, "metal_grey", 6)
    for z in (H * .5, H):
        x, y, _ = corner(0, z)
        m.tube((x, y, z - .05), (x, y, z + .22), .07, "lamp_red", 8)
