# -*- coding: utf-8 -*-
"""Compatibilite : genere le pack du lit avec le pipeline Cycles commun."""
import os

SOURCE = os.path.join(
    r"D:\laragon\www\montsorri-tower", "rendu_photo_lit.py")
code = open(SOURCE, encoding="utf-8").read()
exec(compile(code, SOURCE, "exec"),
     {"__name__": "__main__", "__file__": SOURCE})
