#!/bin/bash
# Dépose un dossier de résultats sur la branche « rendus-video » : video3d/<projet>/<nom>/
# Usage : deposer.sh <dossier> <nom> <message>
set -e
SRC="$1"; NOM="$2"; MSG="$3"
mkdir -p /tmp/depot && rm -rf "/tmp/depot/$NOM" && cp -r "$SRC" "/tmp/depot/$NOM"
rm -rf "/tmp/depot/$NOM/tmp"
git config user.name "video-novastem"; git config user.email "video@novastem.invalid"
git clean -fdxq
git fetch -q origin rendus-video || true
if git rev-parse --verify -q origin/rendus-video >/dev/null; then
  git checkout -q -B rendus-video origin/rendus-video
else
  git checkout -q --orphan rendus-video && git rm -rfq . && echo "Rendus des vidéos 3D" > README.md
fi
mkdir -p "video3d/$PROJET"
rm -rf "video3d/$PROJET/$NOM"
cp -r "/tmp/depot/$NOM" "video3d/$PROJET/$NOM"
git add -A && git commit -qm "$MSG"
# 11/12 : plusieurs vidéos peuvent déposer en même temps : on réessaie en se remettant à jour
for essai in 1 2 3 4 5; do
  git push -q origin rendus-video && break
  sleep $((essai * 5)); git pull -q --rebase origin rendus-video
done
