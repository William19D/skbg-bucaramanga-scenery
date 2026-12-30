"""Small hut on the crest of the western slope, 3.2 x 3 m, video of 24 December 2026 (WlmFC5Kps80) and satellite: pale walls, dark roof with a white edge. Front towards -y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("hut_crest", PROTOTYPE + "hut_crest")
    m.box(-1.75, 1.75, -1.65, 1.65, -.8, .08, "concrete_light", "concrete_light")
    m.box(-1.55, 1.55, -1.45, 1.45, .08, 2.25, "plaster")
    m.box(-1.85, 1.85, -1.75, 1.75, 2.25, 2.37, "tin_white", "roof_dark")
    m.box(-.95, -.10, -1.47, -1.44, .08, 2.02, "pole_bluegrey")
    m.box(.35, 1.25, -1.47, -1.44, 1.05, 1.85, "glass_dark")
    for a in ((.31, .35), (1.25, 1.29)):
        m.box(*a, -1.48, -1.44, 1.01, 1.89, "tin_white")
    for z in ((1.01, 1.05), (1.85, 1.89)):
        m.box(.31, 1.29, -1.48, -1.44, *z, "tin_white")
    m.done(35)
