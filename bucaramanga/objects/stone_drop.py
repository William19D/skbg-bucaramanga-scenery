"""Drain drop of pale painted stone at the foot of the hill, 2.6 m wide, 1.8 m high, with a grey box at its foot, video of 24 December 2026 (WlmFC5Kps80). Front towards -y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("stone_drop", PROTOTYPE + "stone_drop")
    m.hexa([(-1.3, -.55, -.5), (1.3, -.55, -.5), (1.3, 1.2, -.5), (-1.3, 1.2, -.5)], [(-1.2, -.25, 1.8), (1.2, -.25, 1.8), (1.2, 1.2, 1.95), (-1.2, 1.2, 1.95)], "stone_warm")
    m.box(-1.25, 1.25, -.30, 1.2, 1.80, 1.97, "kerb_pale")
    m.box(-.35, .25, -1.05, -.62, -.3, .55, "box_grey")
    m.done(35)
