#!/bin/bash
# deposer.sh dossier avant branche mode : ajoute les traductions du dossier (moins celles qui y étaient avant) à celles d'une branche
# à part, où plusieurs machines écrivent en même temps. La branche ne garde qu'une seule version (pas d'historique), pour ne pas grossir à chaque passage.
set -e
ici=$(cd "$(dirname "$0")" && pwd)
ls "$1"/*.json > /dev/null 2>&1 || { echo "rien à déposer"; exit 0; }
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
for i in 1 2 3 4 5 6 7 8 9 10; do
  rm -rf /tmp/depot; mkdir /tmp/depot; avant=""
  if git fetch -q origin "+refs/heads/$3:refs/remotes/origin/$3" 2> /dev/null; then
    avant=$(git rev-parse "refs/remotes/origin/$3")
    git archive "$avant" | tar x -C /tmp/depot
  fi
  for f in "$1"/*.json; do
    n=$(basename "$f")
    python3 "$ici/fusionner.py" "$f" "$2/$n" "/tmp/depot/$n" "$4"
  done
  for f in "$1"/verifies/*.json; do  # la liste des textes déjà contrôlés par verifier.py
    [ ! -f "$f" ] || python3 "$ici/fusionner.py" "$f" "$2/verifies/$(basename "$f")" "/tmp/depot/verifies/$(basename "$f")" "$4"
  done
  export GIT_INDEX_FILE=/tmp/index; rm -f "$GIT_INDEX_FILE"
  git --work-tree=/tmp/depot add -A .
  arbre=$(git write-tree); unset GIT_INDEX_FILE
  if [ -n "$avant" ] && [ "$arbre" = "$(git rev-parse "$avant^{tree}")" ]; then echo "rien de neuf"; exit 0; fi
  neuf=$(git commit-tree "$arbre" -m "Traductions $(date -u +%F\ %H:%M) [skip ci]")
  if git push -q --force-with-lease="refs/heads/$3:$avant" origin "$neuf:refs/heads/$3"; then exit 0; fi
  sleep $((RANDOM % 15 + 2))
done
exit 1
