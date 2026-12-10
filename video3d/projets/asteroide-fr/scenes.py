"""Vidéo « quasi-lune » v2, version française : les plans sont dans projets/asteroide/scenes_v2.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "asteroide", "scenes_v2.py"),
          encoding="utf-8").read())
