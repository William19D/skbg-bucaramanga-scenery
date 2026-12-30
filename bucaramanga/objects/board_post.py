"""White board on a post, on the lawn beside the tower (video of 22 December 2026, second 280); its text is not legible, so it has only the two dark marks that are seen."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("board_post", PROTOTYPE + "board_post")
    m.box(-.05, .05, -.05, .05, -.4, 1.45, "kerb_yellow", "kerb_yellow")
    m.box(-.40, .40, -.05, .05, 1.40, 2.05, "board_white", "board_white")
    for x in (-.17, .14):
        m.box(x - .07, x + .07, .05, .056, 1.62, 1.84, "ink_black", "ink_black")
    m.done()
