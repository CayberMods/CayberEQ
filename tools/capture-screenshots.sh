#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$SRC/screenshots"
TMP="${TMPDIR:-/tmp}/caybereq-shots"
BIN="$HOME/.local/bin"
mkdir -p "$OUT" "$TMP"

need() {
    command -v "$1" >/dev/null 2>&1 || { echo "Missing '$1'."; exit 1; }
}
need import
need convert
need wmctrl

echo "[1/4] banner + social preview"
python3 "$SRC/tools/make-banner.py"

echo "[2/4] make sure the equalizer is running"
"$BIN/cayber-eq-toggle" on >/dev/null 2>&1 || true
sleep 2

python3 - "$TMP/sample.wav" <<'EOF'
import sys
import wave

import numpy as np

sr = 44100
t = np.linspace(0, 6.0, sr * 6, endpoint=False)
sig = np.zeros_like(t)
for f, a in ((110, .30), (220, .22), (330, .16), (440, .12), (880, .08),
             (1760, .05)):
    sig += a * np.sin(2 * np.pi * f * t)
sig += 0.15 * np.sin(2 * np.pi * (200 + 3000 * (t / 6.0) ** 2) * t)
sig *= 0.35 + 0.65 * np.exp(-((t - 3.0) ** 2) / 1.5)
pcm = (np.clip(sig, -1, 1) * 32767).astype('<i2')
st = np.repeat(pcm.reshape(-1, 1), 2, axis=1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(st.tobytes())
EOF

mapfile -t WINROWS < <(wmctrl -lG | \
    grep -viE 'Desktop|xfce4-panel|plank|conky|cayber-eq|CayberEQ' | \
    awk '{print $1, $3, $4, $5, $6}')
restore() {
    for row in "${WINROWS[@]:-}"; do
        [ -z "$row" ] && continue
        set -- $row
        wmctrl -ir "$1" -e "0,$2,$3,$4,$5" 2>/dev/null || true
    done
}
trap restore EXIT
for row in "${WINROWS[@]:-}"; do
    [ -z "$row" ] && continue
    set -- $row
    wmctrl -ir "$1" -e "0,4000,$3,$4,$5" 2>/dev/null || true
done
sleep 1

echo "[3/4] desktop + animation"
(paplay "$TMP/sample.wav" >/dev/null 2>&1 &)
sleep 1
import -window root "$OUT/desktop.png"

EQWIN="$(xwininfo -root -tree | grep '"cayber-eq"' | grep -v '10x10' | \
         grep -oE '0x[0-9a-f]+' | head -1)"
if [ -n "${EQWIN:-}" ]; then
    rm -f "$TMP"/frame-*.png
    i=0
    while [ $i -lt 36 ]; do
        import -window "$EQWIN" "$(printf '%s/frame-%03d.png' "$TMP" "$i")"
        i=$((i + 1))
        sleep 0.02
    done
    convert "$TMP"/frame-*.png -resize 900x -delay 6 -loop 0 \
            -layers Optimize "$OUT/preview.gif"
    echo "  -> $OUT/preview.gif ($(du -h "$OUT/preview.gif" | cut -f1))"
fi

capture_settings() {
    local lang="$1" file="$2"
    env CAYBER_EQ_LANG="$lang" "$BIN/cayber-eq-settings" >/dev/null 2>&1 &
    local pid=$!
    sleep 4
    local win
    win="$(wmctrl -l | awk 'tolower($0) ~ /caybereq/ {print $1; exit}')"
    if [ -n "$win" ]; then
        local sw sh
        read -r sw sh <<<"$(xdpyinfo | awk '/dimensions:/{print $2}' | tr 'x' ' ')"
        wmctrl -ir "$win" -e "0,$(( (sw - 720) / 2 )),30,720,700"
        wmctrl -ia "$win"
        sleep 2
        local x y w h
        read -r x y w h <<<"$(xwininfo -id "$win" | \
            awk '/Absolute upper-left X/{x=$4} /Absolute upper-left Y/{y=$4} \
                 /Width:/{w=$2} /Height:/{h=$2} END{print x, y, w, h}')"
        local el er et eb
        read -r el er et eb <<<"$(xprop -id "$win" _NET_FRAME_EXTENTS | \
            sed 's/.*= //' | tr ',' ' ')"
        el=${el:-0}; er=${er:-0}; et=${et:-0}; eb=${eb:-0}
        import -window root "$TMP/root-settings.png"
        convert "$TMP/root-settings.png" \
            -crop "$((w + el + er))x$((h + et + eb))+$((x - el))+$((y - et))" \
            +repage "$OUT/$file"
        echo "  -> $OUT/$file"
    fi
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    sleep 1
}

echo "[4/4] settings window"
capture_settings en settings.png
capture_settings id settings-id.png

echo "Done. Files in $OUT:"
ls -la "$OUT"
