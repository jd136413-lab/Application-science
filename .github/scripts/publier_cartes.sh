#!/bin/bash
# Publie les cartes à collectionner. Usage : publier_cartes.sh <dossier des morceaux> <Release> [notes.md]
#  1. un seul fichier cartes-tout.tar dans la Release : la copie de référence, lue par les robots et par le site ;
#  2. relance « Publier le site » : l'appli et la page Jouer lisent les cartes sur le site, d'un coup, jamais à moitié ;
#  3. les morceaux un par un dans la Release, pour les versions de l'appli jusqu'à la 1.0.89. GitHub accepte 1 000
#     demandes par heure et chaque morceau en demande 2 ou 3 : on avance doucement (≈ 1 h 45), l'index en dernier.
set -e
D=$1; TAG=$2; NOTES=$3
[ "$(ls "$D"/*.json.gz | wc -l)" -ge 500 ] || [ "$TAG" = cartes-essai ] || { echo "::error::morceaux manquants"; exit 1; }
tar cf cartes-tout.tar -C "$D" .
for e in 1 2 3 4 5 6 7; do      # limite de GitHub atteinte (« API rate limit ») : elle repart à zéro chaque heure
  gh release upload "$TAG" cartes-tout.tar --clobber && break
  [ $e = 7 ] && exit 1; echo "nouvel essai dans 10 min"; sleep 600
done
[ -z "$NOTES" ] || gh release edit "$TAG" --notes-file "$NOTES"
[ "$TAG" = cartes ] || exit 0
gh workflow run site.yml --ref main || echo "::warning::le site n'a pas pu être relancé"
[ "$MORCEAUX" = non ] && exit 0
for f in $(ls "$D"/*.json.gz) "$D/index.json"; do
  for e in 1 2 3 4; do gh release upload "$TAG" "$f" --clobber && break; echo "nouvel essai : $f"; sleep $((120 * e)); done
  sleep 10
done
