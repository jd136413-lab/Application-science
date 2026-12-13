"""Vidéo « Ton verre d'eau contre tous les océans » (13/12/2026), version en : les plans sont dans projets/verre/scenes_v1.py."""
import os

LANGUE = "en"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "verre", "scenes_v1.py"),
          encoding="utf-8").read())
