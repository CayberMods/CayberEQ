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
SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
DSP_SERVICE="$SYSTEMD_USER_DIR/cayber-eq-dsp.service"
EQ_SINK="cayber_eq_sink"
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

echo "  - mengembalikan output audio & menghentikan DSP"
if [ -x "$BIN_DIR/cayber-eq-dsp" ]; then
    "$BIN_DIR/cayber-eq-dsp" restore >/dev/null 2>&1 || true
elif [ "$(pactl get-default-sink 2>/dev/null)" = "$EQ_SINK" ]; then
    saved="$(sed -n 's/^TARGET=//p' "$CFG_DIR/eq-saved" 2>/dev/null | tail -n1)"
    [ -n "$saved" ] && pactl set-default-sink "$saved" >/dev/null 2>&1 || true
fi
if command -v systemctl >/dev/null 2>&1; then
    systemctl --user disable --now cayber-eq-dsp.service >/dev/null 2>&1 || true
fi
[ -f "$HOME/.cache/cayber-eq/dsp.pid" ] && \
    kill "$(cat "$HOME/.cache/cayber-eq/dsp.pid" 2>/dev/null)" >/dev/null 2>&1 || true

echo "  - menghapus file program"
rm -f  "$BIN_DIR/cayber-eq" \
       "$BIN_DIR/cayber-eq-toggle" \
       "$BIN_DIR/cayber-eq-settings" \
       "$BIN_DIR/cayber-eq-dsp"
rm -f  "$DSP_SERVICE"
if command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload >/dev/null 2>&1 || true
fi
rm -rf "$LIB_DIR"

echo "  - menghapus ikon & menu aplikasi"
rm -f "$ICON_DIR/cayber-eq-on.png" "$ICON_DIR/cayber-eq-off.png" \
      "$ICON_DIR/cayber-eq-settings.png"
rm -f "$APPS_DIR/cayber-eq-settings.desktop"

echo "  - menghapus autostart & tombol desktop"
rm -f "$AUTOSTART_DIR/cayber-eq.desktop"
rm -f "$DESKTOP_DIR/CayberEQ.desktop" "$DESKTOP_DIR/CayberEQ Settings.desktop"

# file DSP yang di-generate selalu dihapus (bukan config pilihan user)
rm -f "$CFG_DIR/filter-chain.conf" "$CFG_DIR/eq-target" "$CFG_DIR/eq-saved"

if [ "$PURGE" = 1 ]; then
    echo "  - menghapus config & cache"
    rm -rf "$CFG_DIR" "$HOME/.cache/cayber-eq"
else
    echo "  - config disimpan di $CFG_DIR (pakai --purge untuk menghapus)"
fi

xfdesktop --reload >/dev/null 2>&1 || true
echo "Selesai. Terima kasih sudah memakai CayberEQ!"
