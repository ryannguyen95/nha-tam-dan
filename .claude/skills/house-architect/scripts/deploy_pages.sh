#!/usr/bin/env bash
# Rebuild the showcase of the CURRENT version, commit everything, push, and wait for GitHub Pages.
# usage: bash .claude/skills/house-architect/scripts/deploy_pages.sh ["commit message"]
# Repo: github.com/ryannguyen95/nha-tam-dan  ->  https://ryannguyen95.github.io/nha-tam-dan/
# Uses the ryannguyen95 gh account (Rynex workspace) and restores whichever account was active before.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
PREV="$(gh api user -q .login 2>/dev/null || true)"
restore() { [ -n "$PREV" ] && [ "$PREV" != "ryannguyen95" ] && gh auth switch --user "$PREV" >/dev/null 2>&1 || true; }
trap restore EXIT
gh auth switch --user ryannguyen95 >/dev/null
git config user.name ryannguyen95
git config user.email dev.phucnguyen@gmail.com
[ "$(git config user.name)" = "ryannguyen95" ] || { echo "git identity not set"; exit 1; }

V="$(grep -m1 'Version hiện tại' output/STATUS.md | grep -oE 'version[0-9]+')"
echo "== building showcase of $V"
python3 .claude/skills/house-architect/scripts/build_showcase.py --version "output/$V"

git add -A
if git diff --cached --quiet; then
  echo "== nothing new to commit"
else
  git commit -q -m "${1:-deploy: $V showcase}"
fi
git push -q origin main
SHA="$(git rev-parse HEAD)"
sleep 8
RUN="$(gh run list --workflow pages.yml --limit 1 --json databaseId,headSha -q ".[] | select(.headSha==\"$SHA\") | .databaseId")"
if [ -z "$RUN" ]; then
  gh workflow run pages.yml >/dev/null
  sleep 6
  RUN="$(gh run list --workflow pages.yml --limit 1 --json databaseId -q '.[0].databaseId')"
fi
gh run watch "$RUN" --exit-status >/dev/null && echo "== deployed: https://ryannguyen95.github.io/nha-tam-dan/"
