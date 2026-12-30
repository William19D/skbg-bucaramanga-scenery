"""One metre of the pale concrete kerb between lawn and road (Street View of August 2023): the road is on the left of +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("kerb", PROTOTYPE + "kerb")
    m.box(0, .15, -.02, 1.02, -.25, .16, "kerb_pale", "kerb_pale")
    m.done()
