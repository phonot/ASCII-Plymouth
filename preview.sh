#!/bin/sh
# Show the installed splash for 8 seconds, without rebooting.  Run: sudo sh preview.sh
[ "$(id -u)" = 0 ] || { echo "Run it with sudo: sudo sh preview.sh"; exit 1; }
plymouthd || exit 1
plymouth --show-splash
sleep 8
plymouth quit
