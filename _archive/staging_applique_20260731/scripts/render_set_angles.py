# -*- coding: utf-8 -*-
"""Compatibilite : rend une serie avec le studio Cycles commun.

L'ancien script gerait un montage separe. Toute nouvelle serie passe maintenant
par render_packshots.py afin de partager les materiaux, l'exposition et les
ombres avec les autres produits.
"""
import os

SCRIPT = os.path.join(os.path.dirname(__file__), "render_packshots.py")
source = open(SCRIPT, encoding="utf-8").read()
exec(compile(source, SCRIPT, "exec"),
     {"__name__": "__main__", "__file__": SCRIPT})
