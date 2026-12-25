# Poton system machine ASCII plymouth theme

ASCII Plymouth theme for my builds

![preview](preview.gif)

| OS | Shows |
|---|---|
| Arch | PSA |
| Kali | PSK |
| Ubuntu | PSU |
| Linux Mint | PSM |
| Fedora | PSF |
| Debian | PSD |
| Raspberry Pi OS | PSR |

The installer reads which OS it is on

## 1. Get Plymouth

| OS | Command |
|---|---|
| Arch | `sudo pacman -S plymouth` |
| Kali, Debian | `sudo apt install plymouth plymouth-themes plymouth-label plymouth-x11` |
| Ubuntu, Mint | `sudo apt install plymouth plymouth-label plymouth-x11` |
| Fedora | `sudo dnf install plymouth plymouth-plugin-script plymouth-plugin-label` |
| Raspberry Pi OS | `sudo apt install plymouth plymouth-themes plymouth-label` |


## 2. Install

    sudo sh install.sh

To choose the name yourself: `sudo sh install.sh kali`


## 4. Preview

    sudo sh preview.sh


## Change it

At the top of `make_images.py`: `SIZE`, `THICKNESS`, `COLOURS` (`"brown"` or `"white"`)
and `NAMES`. Then:

    python3 make_images.py     # needs Pillow and the DejaVu fonts
    sudo sh install.sh

## Undo

    sudo sh uninstall.sh

## If boot gets stuck

Remove `splash` and add `plymouth.enable=0` to the boot entry.

