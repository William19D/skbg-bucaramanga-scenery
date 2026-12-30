"""Grey pole of 9.2 m with a small solar panel at 4.1 m and a cabinet on a post beside its foot, video of 24 December 2026 (WlmFC5Kps80)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("pole_panel", PROTOTYPE + "pole_panel")
    m.box(-.25, .25, -.25, .25, -.6, .06, "concrete_light", "concrete_light")
    m.tube((0, 0, 0), (-.10, 0, 9.2), .062, "pole_grey", 10, .035)
    m.hexa([(-.62, -.28, 3.98), (-.10, -.28, 3.98), (-.10, .22, 4.26), (-.62, .22, 4.26)], [(-.62, -.30, 4.01), (-.10, -.30, 4.01), (-.10, .20, 4.29), (-.62, .20, 4.29)], "pole_grey", "panel_pv")
    m.tube((-.06, 0, 4.05), (-.40, 0, 4.12), .016, "pole_grey", 6)
    m.tube((.62, 0, -.3), (.62, 0, .40), .035, "pole_grey", 6)
    m.box(.44, .80, -.15, .15, .40, 1.28, "box_grey")
    m.done(35)
