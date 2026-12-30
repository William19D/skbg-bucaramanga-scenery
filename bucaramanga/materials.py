"""Materials of SKBG: the shared ones here, those of each group of buildings in buildings/mats_*.py. Colours read on dated photos (research/evidence.md)."""
import glob
import os

MATERIALS = {
    "panel_white": dict(base="metal_white", color=(216, 217, 212), rough=.5, metal=.05, vary=0, streaks=0,
                        aging=dict(runs=.30, reach=1.5, rim=.26, foot=.16, corner=.22, tone=.028, grain=.010)),
    "wall_white": dict(base="paint", color=(212, 211, 204), rough=.72, vary=0, streaks=0, splash=0,
                       aging=dict(runs=.34, reach=2.0, rim=.26, foot=.34, foot_h=.55, corner=.22, tone=.034, grain=.014)),
    "wall_worn": dict(base="paint", color=(202, 199, 189), rough=.8, vary=0, streaks=0, splash=0,
                      aging=dict(runs=.55, reach=2.8, rim=.36, foot=.50, foot_h=.7, corner=.30, tone=.05, grain=.02)),
    "roof_cream": dict(base="roof_zinc", color=(198, 194, 185), rough=.62, metal=.05, vary=0, aging=dict(runs=.34, stains=.16, corner=.25, tone=.05, grain=.016)),
    "roof_white": dict(base="roof_zinc", color=(222, 222, 216), rough=.6, metal=.05, vary=0, aging=dict(runs=.22, stains=.10, corner=.22, tone=.035, grain=.012)),
    "roof_grey": dict(base="roof_zinc", color=(166, 168, 168), rough=.65, metal=.08, vary=.12),
    "duct_silver": dict(base="metal_grey", color=(190, 194, 197), rough=.35, metal=.45),
    "truss_grey": dict(base="metal_grey", color=(122, 128, 134), rough=.55, metal=.2),
    "rail_grey": dict(base="metal_grey", color=(158, 162, 165), rough=.5, metal=.25),
    "terrazzo": dict(base="floor_tile", color=(166, 164, 157), rough=.35, vary=0,          # (185, 185, 178) in the video; X-Plane 11 lights the floor of a hall like one outside, and the paler one of 1.1.0 came out white
                     aging=dict(stones=[(60, .011, (64, 57, 50)), (26, .017, (92, 82, 72)), (110, .006, (120, 113, 102))], tone=.03, corner=.20, panels=dict(w=2.4, h=2.4, joint=.006, dark=.30, tone=.015))),
    "terrazzo_dark": dict(base="floor_tile", color=(92, 92, 94), rough=.4, vary=.05),
    "granite_black": dict(base="floor_tile", color=(40, 40, 42), rough=.2),
    "mast_red": dict(base="red", color=(196, 52, 38), rough=.5),
    "gate_yellow": dict(base="yellow", color=(240, 186, 34), rough=.5),
    "logo_avianca": dict(base="ink", color=(222, 20, 24)),                      # brand colours, from the official files
    "logo_clic": dict(base="ink", color=(224, 16, 66)),
    "logo_satena_blue": dict(base="ink", color=(20, 50, 78)),
    "logo_satena_red": dict(base="ink", color=(184, 26, 32)),
    "logo_satena_yellow": dict(base="ink", color=(250, 208, 20)),
    "logo_latam_blue": dict(base="ink", color=(27, 0, 136)),
    "logo_latam_red": dict(base="ink", color=(237, 22, 80)),
    "door_orange": dict(base="orange", color=(236, 112, 38), rough=.5),
}
for _f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "buildings", "mats_*.py"))):
    _s = {"__file__": _f, "__name__": "mats"}
    with open(_f, encoding="utf-8") as _h:
        exec(compile(_h.read(), _f, "exec"), _s)
    MATERIALS.update(_s["MATERIALS"])
