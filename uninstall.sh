#!/usr/bin/env bash
#
#  CayberEQ - uninstaller
#
#  Pemakaian:
#     ./uninstall.sh             # hapus program, config tetap disimpan
#     ./uninstall.sh --purge     # hapus semuanya termasuk config
#     ./uninstall.sh --yes       # tanpa konfirmasi
#
set -euo pipefail

BIN_DIR="$HOME/.local/bin"
LIB_DIR="$HOME/.local/lib/cayber-eq"
CFG_DIR="$HOME/.config/cayber-eq"
ICON_DIR="$HOME/.local/share/icons/hicolor/128x128/apps"
APPS_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"

PURGE=0
ASSUME_YES=0
for arg in "$@"; do
    case "$arg" in
        --purge) PURGE=1 ;;
        -y|--yes) ASSUME_YES=1 ;;
        -h|--help)
            sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^#  \{0,1\}//'
            exit 0 ;;
    esac
done

ask() {
    [ "$ASSUME_YES" = 1 ] && return 0
    local reply
    printf '?  %s [y/N] ' "$1"
    read -r reply || true
    case "$reply" in [yY]*) return 0 ;; *) return 1 ;; esac
}

echo "CayberEQ - uninstall"
ask "Hapus CayberEQ dari sistem?" || { echo "Dibatalkan."; exit 0; }

echo "  - menghentikan proses"
pkill -f '^python3 .*/cayber-eq$' 2>/dev/null || true

echo "  - menghapus file program"
rm -f  "$BIN_DIR/cayber-eq" \
       "$BIN_DIR/cayber-eq-toggle" \
       "$BIN_DIR/cayber-eq-settings"
rm -rf "$LIB_DIR"

echo "  - menghapus ikon & menu aplikasi"
rm -f "$ICON_DIR/cayber-eq-on.png" "$ICON_DIR/cayber-eq-off.png" \
      "$ICON_DIR/cayber-eq-settings.png"
rm -f "$APPS_DIR/cayber-eq-settings.desktop"

echo "  - menghapus autostart & tombol desktop"
rm -f "$AUTOSTART_DIR/cayber-eq.desktop"
rm -f "$DESKTOP_DIR/CayberEQ.desktop" "$DESKTOP_DIR/CayberEQ Settings.desktop"

if [ "$PURGE" = 1 ]; then
    echo "  - menghapus config & cache"
    rm -rf "$CFG_DIR" "$HOME/.cache/cayber-eq"
else
    echo "  - config disimpan di $CFG_DIR (pakai --purge untuk menghapus)"
fi

xfdesktop --reload >/dev/null 2>&1 || true
echo "Selesai. Terima kasih sudah memakai CayberEQ!"
