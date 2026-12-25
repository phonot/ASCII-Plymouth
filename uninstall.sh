#!/bin/sh
# Go back to the old splash.  Run: sudo sh uninstall.sh
set -e
dest=/usr/share/plymouth/themes/photon
state=/var/lib/photon-splash

[ "$(id -u)" = 0 ] || { echo "Run it with sudo: sudo sh uninstall.sh"; exit 1; }
[ -d "$dest" ] || { echo "Photon is not installed."; exit 0; }
previous=$(cat "$state/previous" 2>/dev/null || true)

if command -v plymouth-set-default-theme >/dev/null; then
  rm -rf "$dest"
  plymouth-set-default-theme -R "${previous:-details}"
else
  update-alternatives --remove default.plymouth "$dest/photon.plymouth"
  if [ -f "$previous" ] &&
     [ "$(readlink -f /usr/share/plymouth/themes/default.plymouth)" != "$previous" ]; then
    update-alternatives --set default.plymouth "$previous"
  fi
  rm -rf "$dest"
  update-initramfs -u
fi
rm -rf "$state"
echo "Removed."
