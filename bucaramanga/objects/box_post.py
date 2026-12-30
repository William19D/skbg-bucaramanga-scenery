"""White instrument box on a post with a thin rod, on the hill beside the strip, video of 24 December 2026 (WlmFC5Kps80)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("box_post", PROTOTYPE + "box_post")
    m.tube((0, 0, -.4), (0, 0, .72), .035, "pole_grey", 7)
    m.box(-.26, .26, -.18, .18, .72, 1.22, "tin_white")
    m.tube((.16, 0, 1.22), (.16, 0, 1.78), .016, "ant_white", 6)
    m.done(35)
