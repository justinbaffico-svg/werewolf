#!/bin/bash
# Build the SD card download: unzip it onto the root of the card.
set -euo pipefail
cd "$(dirname "$0")"
t=$(mktemp -d)
mkdir -p "$t/App/Werewolf"
cp app/config.json app/launch.sh app/icon.png app/werewolf "$t/App/Werewolf/"
rm -f Werewolf-MiyooMini.zip
(cd "$t" && zip -qrX - App) > Werewolf-MiyooMini.zip
rm -r "$t"
ls -la Werewolf-MiyooMini.zip
