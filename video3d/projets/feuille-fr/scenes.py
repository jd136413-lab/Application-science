"""Vidéo « Plie une feuille 42 fois » (15/12/2026), version fr : les plans sont dans projets/feuille/scenes_v1.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "feuille", "scenes_v1.py"),
          encoding="utf-8").read())
