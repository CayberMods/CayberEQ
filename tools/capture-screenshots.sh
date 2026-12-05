#!/usr/bin/env bash
#
#  CayberEQ - ambil screenshot otomatis untuk README.
#
#  Menghasilkan:
#    screenshots/desktop.png    - desktop dengan equalizer aktif
#    screenshots/settings.png   - window pengaturan
#    screenshots/preview.gif    - animasi bar
#    screenshots/banner.png     - banner (dari tools/make-banner.py)
#
#  Butuh: ImageMagick (import/convert), wmctrl, xdotool (opsional),
#         paplay (pulseaudio-utils), python3 + pycairo.
#
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$SRC/screenshots"
TMP="${TMPDIR:-/tmp}/caybereq-shots"
BIN="$HOME/.local/bin"
mkdir -p "$OUT" "$TMP"

need() { command -v "$1" >/dev/null 2>&1 || { echo "Butuh '$1'."; exit 1; }; }
need import; need convert; need wmctrl

echo "[1/4] banner"
python3 "$SRC/tools/make-banner.py"

echo "[2/4] pastikan equalizer jalan"
"$BIN/cayber-eq-toggle" on >/dev/null 2>&1 || true
sleep 2

# nada contoh 6 detik supaya bar bergerak
python3 - "$TMP/sample.wav" <<'EOF'
import sys, wave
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
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(st.tobytes())
EOF

# pindahkan window aplikasi ke luar layar (bukan widget desktop)
# catatan: sebagian window (mis. terminal) menolak di-hide, jadi digeser.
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

echo "[3/4] desktop + animasi"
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

echo "[4/4] window pengaturan"
"$BIN/cayber-eq-settings" >/dev/null 2>&1 &
SETPID=$!
sleep 4
SETWIN="$(wmctrl -l | awk '/Pengaturan Equalizer/{print $1; exit}')"
if [ -n "$SETWIN" ]; then
    read -r SW SH <<<"$(xdpyinfo | awk '/dimensions:/{print $2}' | tr 'x' ' ')"
    wmctrl -ir "$SETWIN" -e "0,$(( (SW - 720) / 2 )),30,720,700"
    wmctrl -ia "$SETWIN"
    sleep 2
    read -r X Y W H <<<"$(xwininfo -id "$SETWIN" | \
        awk '/Absolute upper-left X/{x=$4} /Absolute upper-left Y/{y=$4} \
             /Width:/{w=$2} /Height:/{h=$2} END{print x, y, w, h}')"
    read -r EL ER ET EB <<<"$(xprop -id "$SETWIN" _NET_FRAME_EXTENTS | \
        sed 's/.*= //' | tr ',' ' ')"
    EL=${EL:-0}; ER=${ER:-0}; ET=${ET:-0}; EB=${EB:-0}
    import -window root "$TMP/root-settings.png"
    convert "$TMP/root-settings.png" \
        -crop "$((W + EL + ER))x$((H + ET + EB))+$((X - EL))+$((Y - ET))" \
        +repage "$OUT/settings.png"
fi
kill "$SETPID" 2>/dev/null || true

echo "Selesai. File di $OUT:"
ls -la "$OUT"
