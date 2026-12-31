#!/usr/bin/env bash
# release.sh X.Y.Z: PUBLISHES. Turns the changelog's Unreleased section into X.Y.Z, commits, tags and pushes;
# the tag starts .github/workflows/release.yml (GitHub release + CurseForge).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
V="${1:?usage: release.sh X.Y.Z}"
[ "$(git branch --show-current)" = main ] || { echo "Not on main" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "Commit your changes first" >&2; exit 1; }
git fetch -q origin main --tags
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || { echo "main and origin/main differ" >&2; exit 1; }
! git rev-parse -q --verify "refs/tags/v$V" >/dev/null || { echo "v$V already exists" >&2; exit 1; }
sed -i "s/^## \[Unreleased\]$/## [Unreleased]\n\n## [$V] - $(date +%F)/" CHANGELOG.md
python3 scripts/check.py "$V" || { git checkout -q CHANGELOG.md; exit 1; }
git commit -qam "Release $V"
git tag -a "v$V" -m "v$V"
git push -q --atomic origin main "v$V"
echo "v$V pushed: GitHub Actions is publishing it."
