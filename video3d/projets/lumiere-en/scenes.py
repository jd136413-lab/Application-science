"""Vidéo « Le rayon de soleil a 170 000 ans » (13/12/2026), version en : les plans sont dans projets/lumiere/scenes_v1.py."""
import os

LANGUE = "en"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lumiere", "scenes_v1.py"),
          encoding="utf-8").read())
