#!/usr/bin/env bash
# deploy.sh: copies the addon to the local game (WOW_ADDONS). Publishes nothing.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
DEST="${WOW_ADDONS:-/mnt/d/Games/World of Warcraft/_forever_/Interface/AddOns}"
[ -d "$DEST/Polestar" ] || { echo "Polestar not found in $DEST" >&2; exit 1; }
rsync -r --delete --checksum DarnassusRep_Polestar/ "$DEST/DarnassusRep_Polestar/"
echo "Installed in $DEST"
