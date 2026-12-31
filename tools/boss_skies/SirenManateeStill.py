"""The sky of SirenManatee.py with a low moon and its mirror under the horizon: the film's first three pictures (GreySky until the ring opens). Only this one is used:
    python tools/section_sky.py SirenManateeStillGrey"""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("siren_sky", pathlib.Path(__file__).with_name("SirenManatee.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
S.MOON, S.MIRROR = 14, True


def storm(d, elev, az):
    S.K = K                                                              # section_sky's helpers
    return S.storm(d, elev, az)


home = storm
