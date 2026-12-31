#!/usr/bin/env bash
# package.sh: dist/DarnassusRep_Polestar-<version>.zip, with the addon folder at its top level.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
A=DarnassusRep_Polestar
V=$(sed -n 's/^## Version: *//p' "$A/$A.toc" | tr -d '\r')
mkdir -p dist
rm -f "dist/$A-$V.zip"
zip -qrX "dist/$A-$V.zip" "$A"
echo "dist/$A-$V.zip"
