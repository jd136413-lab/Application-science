#!/bin/bash
# place_libre.sh commande… : attend l'une des 4 places de calcul de la machine, puis lance la commande (partage entre films)
mkdir -p /tmp/places
while :; do for i in 1 2 3 4; do exec 9>/tmp/places/$i; if flock -n 9; then exec nice -n 5 "$@"; fi; done; sleep 0.$((RANDOM%9+1)); done
