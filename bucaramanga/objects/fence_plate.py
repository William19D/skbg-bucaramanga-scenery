"""White plate, 45 cm, that hangs from the western perimeter fence every few metres, video of 24 December 2026 (WlmFC5Kps80). Its text cannot be read, so it stays plain. The airfield is towards -x."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("fence_plate", PROTOTYPE + "fence_plate")
    m.box(-.075, -.060, -.225, .225, 1.22, 1.67, "board_white")
    for y in (-.20, .20):
        m.box(-.062, .0, y - .012, y + .012, 1.24, 1.65, "pole_grey")
    m.done(35)
