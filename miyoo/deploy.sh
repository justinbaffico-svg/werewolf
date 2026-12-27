#!/bin/bash
# Copy the game to a Miyoo Mini Plus (OnionOS) over an SSH connection you have already opened:
#   ssh -fNM -S ~/.ssh/miyoo.sock -o ControlPersist=12h onion@<the Miyoo's address>
# Saves on the device are left alone. The new binary only replaces the old one after its checksum matches.
set -euo pipefail
cd "$(dirname "$0")/app"
host="onion@${MIYOO_HOST:?set MIYOO_HOST to the address shown under Apps > Tweaks > Network}"
sock="${MIYOO_SOCK:-$HOME/.ssh/miyoo.sock}"
dest=/mnt/SDCARD/App/Werewolf
ssh -S "$sock" -O check "$host"
sum=$(md5 -q werewolf 2>/dev/null || md5sum werewolf | cut -d' ' -f1)
COPYFILE_DISABLE=1 tar -czf - config.json launch.sh icon.png werewolf | ssh -S "$sock" "$host" "
  set -e; mkdir -p $dest/.incoming; cd $dest/.incoming; gzip -dc | tar -xf -
  test \"\$(md5sum werewolf | cut -d' ' -f1)\" = $sum
  chmod +x launch.sh werewolf; for f in config.json launch.sh icon.png werewolf; do mv -f \$f ../\$f; done
  cd ..; rmdir .incoming; sync; ls -la"
