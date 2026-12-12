#!/usr/bin/env bash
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

usage() {
    cat <<EOF
CayberEQ uninstaller

  ./uninstall.sh           remove the app, keep profiles & config
  ./uninstall.sh --purge   also remove profiles & config
  ./uninstall.sh --yes     skip confirmation
  ./uninstall.sh --help    show this help
EOF
}

for arg in "$@"; do
    case "$arg" in
        --purge) PURGE=1 ;;
        -y|--yes) ASSUME_YES=1 ;;
        -h|--help)
            usage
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
ask "Remove CayberEQ from the system?" || { echo "Cancelled."; exit 0; }

echo "  - stopping processes"
pkill -f '^python3 .*/cayber-eq$' 2>/dev/null || true

echo "  - restoring audio output & stopping DSP"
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

echo "  - removing program files"
rm -f  "$BIN_DIR/cayber-eq" \
       "$BIN_DIR/cayber-eq-toggle" \
       "$BIN_DIR/cayber-eq-settings" \
       "$BIN_DIR/cayber-eq-dsp"
rm -f  "$DSP_SERVICE"
if command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload >/dev/null 2>&1 || true
fi
rm -rf "$LIB_DIR"

echo "  - removing icons & application menu"
rm -f "$ICON_DIR/cayber-eq-on.png" "$ICON_DIR/cayber-eq-off.png" \
      "$ICON_DIR/cayber-eq-settings.png"
rm -f "$APPS_DIR/cayber-eq-settings.desktop"

echo "  - removing autostart & desktop button"
rm -f "$AUTOSTART_DIR/cayber-eq.desktop"
rm -f "$DESKTOP_DIR/CayberEQ.desktop" "$DESKTOP_DIR/CayberEQ Settings.desktop"

rm -f "$CFG_DIR/filter-chain.conf" "$CFG_DIR/eq-target" "$CFG_DIR/eq-saved"

if [ "$PURGE" = 1 ]; then
    echo "  - removing config & cache"
    rm -rf "$CFG_DIR" "$HOME/.cache/cayber-eq"
else
    echo "  - config kept in $CFG_DIR (use --purge to remove it)"
fi

xfdesktop --reload >/dev/null 2>&1 || true
echo "Done. Thanks for using CayberEQ!"
