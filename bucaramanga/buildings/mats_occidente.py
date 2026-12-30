"""Materials of the houses west of the runway (occidente.py). Colours: satellite picture of 2026 and the video of 24 December 2026."""
MATERIALS = {
    "oc_white": dict(base="plaster", color=(226, 227, 223), streaks=.10, splash=.12),
    "oc_cream": dict(base="plaster", color=(206, 198, 180), streaks=.14, splash=.16),
    "oc_deck": dict(base="roof_membrane", color=(158, 158, 154), vary=.14),
    "oc_slate": dict(base="roof_zinc", color=(78, 74, 80), rough=.75, metal=.05, vary=.10),
    "oc_clay": dict(base="roof_zinc", color=(186, 112, 84), rough=.85, metal=0, vary=.14),
    "oc_red": dict(base="roof_zinc", color=(152, 62, 52), rough=.8, metal=.05, vary=.12),
    "oc_blue": dict(base="roof_zinc", color=(58, 84, 148), rough=.6, metal=.1, vary=.10),
    "oc_dark": dict(base="roof_zinc", color=(74, 74, 72), rough=.85, metal=0, vary=.14),
    "oc_zinc": dict(base="roof_zinc", color=(168, 170, 168), rough=.6, metal=.2, vary=.14),
    "oc_tent": dict(base="white", color=(236, 236, 232), rough=.8, vary=.03),
    "oc_front": dict(base="plaster", color=(98, 80, 66), streaks=.12, splash=.12),
    "oc_wood": dict(base="wood", color=(122, 98, 74)),
}
