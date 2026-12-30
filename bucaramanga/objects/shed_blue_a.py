"""Shed with a blue roof on the meadow of the air traffic building, 13.1 x 4.9 m: plan, colours and white edge from the satellite (2026). Height, walls and door are supposed. Long side along y."""
from aptkit.mesh import PROTOTYPE, Mesh


def shed(name, w, l, parts, white):
    """w along x, l along y; parts: [(share of the length, material)]; white: sides of the roof with a white edge."""
    m = Mesh(name, PROTOTYPE + name)
    x, y = w / 2 - .25, l / 2 - .25
    m.box(-x - .2, x + .2, -y - .2, y + .2, -.6, .06, "concrete_light", "concrete_light")
    m.box(-x, x, -y, y, .06, 2.42, "tin_white")
    for s in (-1, 1):
        m.box(min(s * x, s * (x + .03)), max(s * x, s * (x + .03)), -y * .5 - .9, -y * .5 + .9, 1.1, 1.9, "glass_dark")
        m.box(min(s * x, s * (x + .03)), max(s * x, s * (x + .03)), y * .4 - .45, y * .4 + .45, .06, 2.08, "cab_blue")
    a = -l / 2
    for share, mat in parts:
        b = a + l * share
        for s in (-1, 1):                                                          # low gable along y
            c = [(0, a, 2.80), (0, b, 2.80), (s * w / 2, b, 2.46), (s * w / 2, a, 2.46)]
            c = c if s < 0 else c[::-1]
            m.hexa([(q[0], q[1], q[2] - .05) for q in c], c, mat)
        a = b
    for s in (-1, 1):
        m.face([(-x, s * y, 2.42), (x, s * y, 2.42), (x, s * y, 2.47), (0, s * y, 2.76), (-x, s * y, 2.47)][::-s], "tin_white")
    if "y" in white:
        m.box(-w / 2, w / 2, -l / 2 - .5, -l / 2 - .01, 2.40, 2.47, "tin_white")
    if "x" in white:
        m.box(-w / 2 - .5, -w / 2 - .01, -l / 2, l / 2, 2.40, 2.47, "tin_white")
    m.done(35)


def build(ap):
    shed("shed_blue_a", 4.9, 13.1, ((.28, "shed_blue"), (.49, "shed_sky"), (.23, "shed_blue")), "y")
