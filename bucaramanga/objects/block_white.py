"""White block at the yard of the works (satellite: 1.3 x .6 m from above, seven of them in a row). Its height is not visible: .6 m is supposed. Long side along +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("block_white", PROTOTYPE + "block_white")
    m.hexa([(-.30, -.65, -.12), (.30, -.65, -.12), (.30, .65, -.12), (-.30, .65, -.12)], [(-.27, -.62, .60), (.27, -.62, .60), (.27, .62, .60), (-.27, .62, .60)], "drum_white", bottom=False)
    m.done()
