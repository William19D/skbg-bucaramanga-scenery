"""Stone obelisk of the little brick square beside the avenue, 6.6 m, with a dark plaque towards +x (Street View of August 2023). The words of the plaque cannot be read, so it is plain."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("obelisk", PROTOTYPE + "obelisk")
    sq = lambda a, z: [(-a, -a, z), (a, -a, z), (a, a, z), (-a, a, z)]
    m.tube((0, 0, -.4), (0, 0, .16), 1.75, "kerb_pale", 24)
    m.tube((0, 0, .1), (0, 0, .32), 1.42, "kerb_pale", 24)
    m.hexa(sq(.90, .28), sq(.78, 2.10), "stone_warm")
    m.hexa(sq(.66, 2.06), sq(.27, 6.35), "stone_warm")
    m.hexa(sq(.27, 6.34), sq(.05, 6.62), "stone_warm")
    m.face([(.871, -.34, .78), (.871, .34, .78), (.805, .34, 1.78), (.805, -.34, 1.78)], "ink_black")
    m.done()
