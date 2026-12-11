"""Vidéo « Plus d'arbres que d'étoiles » (11/12/2026), version fr : les plans sont dans projets/arbres/scenes_v1.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arbres", "scenes_v1.py"),
          encoding="utf-8").read())
