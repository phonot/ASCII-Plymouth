#!/bin/sh
# sudo sh install.sh          system decidce theme
# sudo sh install.sh kali     you decide theme
set -e
here=$(cd "$(dirname "$0")" && pwd)
dest=/usr/share/plymouth/themes/photon
state=/var/lib/photon-splash

[ "$(id -u)" = 0 ] || { echo "Run it with sudo: sudo sh install.sh"; exit 1; }
command -v plymouthd >/dev/null || { echo "Plymouth is not installed. See README.md."; exit 1; }
find /usr/lib /usr/lib64 -path '*plymouth/script.so' 2>/dev/null | grep -q . ||
  { echo "Plymouth's script plugin is missing. See README.md."; exit 1; }

os=$1
if [ -z "$os" ]; then
  os=$(. /etc/os-release; echo "$ID")
  if [ -f /etc/rpi-issue ]; then os=raspberry; fi
fi
case "$os" in
  linuxmint) os=mint ;;
  raspbian) os=raspberry ;;
esac
[ -f "$here/theme/os-$os.png" ] || {
  echo "No name for '$os'. Choose: arch kali ubuntu mint fedora debian raspberry"; exit 1; }

if command -v plymouth-set-default-theme >/dev/null; then
  previous=$(plymouth-set-default-theme)
elif command -v update-initramfs >/dev/null; then
  previous=$(readlink -f /usr/share/plymouth/themes/default.plymouth || true)
else
  echo "There for this OS does not exisit yet."; exit 1
fi
mkdir -p "$state"
case "$previous" in
  */themes/photon/*|photon) ;;          # reinstalling
  *) echo "$previous" > "$state/previous" ;;
esac

rm -rf "$dest"
mkdir -p "$dest"
for f in "$here"/theme/*; do
  case "${f##*/}" in
    os-*) ;;
    *) cp "$f" "$dest"/ ;;
  esac
done
cp "$here/theme/os-$os.png" "$dest/center.png"

if command -v plymouth-set-default-theme >/dev/null; then
  plymouth-set-default-theme -R photon
else
  update-alternatives --install /usr/share/plymouth/themes/default.plymouth \
    default.plymouth "$dest/photon.plymouth" 100
  update-alternatives --set default.plymouth "$dest/photon.plymouth"
  update-initramfs -u
fi

echo "Installed the '$os' version."
if [ -f /etc/mkinitcpio.conf ] &&
   ! grep -qs '^HOOKS=.*plymouth' /etc/mkinitcpio.conf /etc/mkinitcpio.conf.d/*.conf; then
  echo "NOTE: add 'plymouth' to HOOKS (README, Arch), then run: sudo mkinitcpio -P"
fi
if ! grep -qwE 'splash|rhgb' /proc/cmdline; then
  echo "NOTE: your kernel options have no 'splash' yet (README, step 3)."
fi
echo "Preview it: sudo sh preview.sh"
