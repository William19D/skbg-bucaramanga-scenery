"""The "parqueadores" of Talma at gates 1 to 5: they guide the aircraft of the user and need no plugin.   apt.py marshallers bucaramanga bake | write | entries | test

Source: the first four seconds of video V1 (24 December 2026, research/evidence.md): the person who parks the aircraft at stand 4, seen from behind. Orange vest with the word mark of Talma and
PARQUEADOR on the back, yellow-green sleeves, navy cap, ear defenders and two plain orange wands, both arms up in a V. The front of the vest is not visible: its strips repeat those of the back.

The person of the video stands on the axis of the stand (measured: .1 m beside it, +-.4; research/cameras/puesto4_v1.json) and 15.2 m ahead of the start position, in the middle of the service lane. These
stand on the axis too (since 26 December 2026), but 12 m ahead: they never leave, and the tug of X-Plane drives in that lane; the painted number of the stand lies right in
front of their feet. They move only while an aircraft is in front of their own gate. Supposed: that the other four stands work the same way, and the
place beside the nose, on the side without the bridge, where they wait while an aircraft is parked: out of the way of the tug, also while it turns in from the lane."""
NAME = "SKBG_Parqueador"
LOOK = dict(decals=[dict(image="textures/parqueador_espalda.png", at=(0, 1.262), size=(.172, .1066))])
AT, ASIDE = (0, 12.0), (4.6, 8.0)
FROM = ("e3", "f2")                                                             # C1 and C2, where they reach the apron
# The nose wheel stops on the painted bars: yellow ones of stands 2 to 5 (B737, A320, A319 on the far one, ATR on the near one), pale one of stand 1 between the names A320 and A319 of its plates
STANDS = {"1": dict(jet=-.5), "2": dict(jet=-.33, prop=-5.38), "3": dict(jet=-.32, prop=-5.37), "4": dict(jet=-.32, prop=-5.37), "5": dict(jet=-.32, prop=-5.37)}
SAID = {"rest": "quieto", "left": "gire a la izquierda", "right": "gire a la derecha", "ahead": "siga derecho", "slow": "más despacio", "ready": "prepárese para parar", "cross": "pare"}    # words under the film
