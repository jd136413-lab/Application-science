"""Vidéo « Cléopâtre est plus proche de nous que des pyramides » (15/12/2026), version fr : les plans sont dans projets/cleopatre/scenes_v1.py."""
import os

LANGUE = "fr"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cleopatre", "scenes_v1.py"),
          encoding="utf-8").read())
