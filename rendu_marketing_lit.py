# -*- coding: utf-8 -*-
"""Compatibilite : le pack marketing du lit utilise le rendu photo commun."""
import os

SOURCE = os.path.join(
    r"D:\laragon\www\montsorri-tower", "rendu_photo_lit.py")
code = open(SOURCE, encoding="utf-8").read()
exec(compile(code, SOURCE, "exec"),
     {"__name__": "__main__", "__file__": SOURCE})
