"""Four metres of the pale concrete kerb between lawn and road (Street View of August 2023): the road is on the left of +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("kerb_long", PROTOTYPE + "kerb_long")
    m.box(0, .15, -.02, 4.02, -.25, .16, "kerb_pale", "kerb_pale")
    m.done()
