"""Vidéo « Au plus près du Soleil, et les Quadrantides » (13/12/2026), version fr : les plans sont dans projets/perihelie/scenes_v1.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perihelie", "scenes_v1.py"),
          encoding="utf-8").read())
