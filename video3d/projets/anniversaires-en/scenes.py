"""Vidéo « 23 personnes, même anniversaire ? » (15/12/2026), version en : les plans sont dans projets/anniversaires/scenes_v1.py."""
import os

LANGUE = "en"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "anniversaires", "scenes_v1.py"),
          encoding="utf-8").read())
