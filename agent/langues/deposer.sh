#!/bin/bash
# deposer.sh fichier nom branche : range un fichier sur une branche à part, où chaque langue écrit en même temps que les autres.
set -e
test -s "$1" || { echo "rien à déposer"; exit 0; }
cp "$1" /tmp/fichier
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
rm -rf /tmp/depot; git worktree prune
for i in 1 2 3 4 5 6 7 8 9 10; do
  if git fetch -q origin "$3"; then
    git worktree add -q -f --detach /tmp/depot FETCH_HEAD
  else
    git worktree add -q -f --detach /tmp/depot HEAD
    (cd /tmp/depot && git checkout -q --orphan "neuve$i" && git rm -rfq .)
  fi
  cp /tmp/fichier "/tmp/depot/$2"
  if (cd /tmp/depot && git add "$2" && { git diff --cached --quiet && echo "rien de neuf" || { git commit -qm "$2 [skip ci]" && git push -q origin "HEAD:refs/heads/$3"; }; }); then
    exit 0
  fi
  git worktree remove -f /tmp/depot
  sleep $((RANDOM % 10 + 2))
done
exit 1
