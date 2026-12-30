"""White cabinet on the lawn beside the tower, 1.4 x .7 x 1.25 m: size and place from four frames of the video of 22 December 2026 (289.2-292.2 s) with solved cameras."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("cabinet_white", PROTOTYPE + "cabinet_white")
    m.box(-.78, .78, -.43, .43, -.4, .12, "concrete_light", "concrete_light")
    m.box(-.70, .70, -.35, .35, .11, 1.21, "box_white")
    m.box(-.73, .73, -.38, .38, 1.20, 1.25, "box_white")
    for x in (-.006, -.69, .678):
        m.box(x, x + .012, .345, .356, .16, 1.18, "box_grey")
    for x in (-.10, .10):
        m.box(x - .015, x + .015, .345, .375, .62, .76, "metal_dark")
    m.done(35)
