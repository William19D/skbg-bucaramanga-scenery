"""Lattice mast of the weather station beside the glide path, video of 24 December 2026 (WlmFC5Kps80): 4.4 m in red, white and red, white instruments on top and a thin rod up to 5.6 m."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("met_mast", PROTOTYPE + "met_mast")
    m.box(-.42, .42, -.42, .42, -.7, .10, "concrete_light", "concrete_light")
    legs = [(-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)]
    tone = lambda z: "ant_white" if 1.6 < z < 2.9 else "ant_red"
    cuts = [.08, .52, 1.06, 1.6, 2.03, 2.46, 2.9, 3.4, 3.9, 4.4]
    for a, b in zip(cuts, cuts[1:]):
        c = tone((a + b) / 2)
        for k in range(4):
            p, q = legs[k], legs[(k + 1) % 4]
            m.tube((*p, a), (*p, b), .024, c, 6)
            m.tube((*(p if cuts.index(a) % 2 else q), a), (*(q if cuts.index(a) % 2 else p), b), .012, c, 4)
            m.tube((*p, b), (*q, b), .012, c, 4)
    m.box(-.21, .21, -.21, .21, 4.38, 4.46, "pole_grey")
    m.tube((-.55, 0, 4.42), (.55, 0, 4.42), .022, "pole_grey", 6)
    for x in (-.50, .50):
        m.tube((x, 0, 4.42), (x, 0, 4.72), .018, "pole_grey", 6)
        m.tube((x, 0, 4.70), (x, 0, 4.86), .075, "ant_white", 10)
    m.box(-.16, .16, -.13, .13, 4.45, 4.78, "ant_white")
    m.tube((0, 0, 4.7), (0, 0, 5.6), .014, "pole_grey", 6)
    m.done(35)
