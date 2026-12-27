#!/bin/sh
cd "$(dirname "$0")" || exit 1
export HOME="$PWD"
./werewolf > last-run.log 2>&1
sync
