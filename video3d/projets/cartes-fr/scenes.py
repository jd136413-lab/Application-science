"""Vidéo « Ce paquet de cartes n'a jamais existé » (15/12/2026), version fr : les plans sont dans projets/cartes/scenes_v1.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cartes", "scenes_v1.py"),
          encoding="utf-8").read())
