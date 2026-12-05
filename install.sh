#!/usr/bin/env bash
#
#  CayberEQ - installer otomatis
#  Visualizer spektrum + equalizer DSP (PipeWire filter-chain)
#
#  Pemakaian:
#     ./install.sh              # instal + langsung jalankan
#     ./install.sh --yes        # tanpa konfirmasi (non-interaktif)
#     ./install.sh --no-start   # instal saja, jangan jalankan
#     ./install.sh --uninstall  # hapus (sama dengan ./uninstall.sh)
#
set -euo pipefail

APP="CayberEQ"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

BIN_DIR="$HOME/.local/bin"
LIB_DIR="$HOME/.local/lib/cayber-eq"
CFG_DIR="$HOME/.config/cayber-eq"
CFG_FILE="$CFG_DIR/config.conf"
ICON_DIR="$HOME/.local/share/icons/hicolor/128x128/apps"
APPS_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
DSP_SERVICE="$SYSTEMD_USER_DIR/cayber-eq-dsp.service"
PIPEWIRE_BIN="$(command -v pipewire 2>/dev/null || echo /usr/bin/pipewire)"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"

ASSUME_YES=0
NO_START=0

for arg in "$@"; do
    case "$arg" in
        -y|--yes)      ASSUME_YES=1 ;;
        --no-start)    NO_START=1 ;;
        -h|--help)
            sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^#  \{0,1\}//'
            exit 0 ;;
        --uninstall)
            exec "$SRC/uninstall.sh" "${@:2}" ;;
        *) echo "Opsi tidak dikenal: $arg (coba --help)"; exit 1 ;;
    esac
done

# ------------------------------------------------------------------ warna --
if [ -t 1 ]; then
    C_R=$'\e[0m'; C_B=$'\e[1m'; C_P=$'\e[35m'; C_G=$'\e[32m'
    C_Y=$'\e[33m'; C_RD=$'\e[31m'; C_D=$'\e[2m'
else
    C_R=''; C_B=''; C_P=''; C_G=''; C_Y=''; C_RD=''; C_D=''
fi

say()  { printf '%s\n' "$*"; }
ok()   { printf '%s  %s%s\n' "${C_G}OK${C_R}" "$*"; }
warn() { printf '%s  %s%s\n' "${C_Y}!!${C_R}" "$*"; }
die()  { printf '%s  %s%s\n' "${C_RD}XX${C_R}" "$*" >&2; exit 1; }

ask() {
    [ "$ASSUME_YES" = 1 ] && return 0
    local reply
    printf '%s  %s [Y/n] ' "${C_P}?${C_R}" "$1"
    read -r reply || true
    case "${reply:-y}" in [yY]*) return 0 ;; *) return 1 ;; esac
}

banner() {
    say ""
    say "${C_P}${C_B}   ______                  __         ______  ____ ${C_R}"
    say "${C_P}${C_B}  / ____/___ ___  __  __ / /_  ___  / ____/ / __ \\${C_R}"
    say "${C_P}${C_B} / /   / __ \`/ / / / / / __ \\/ _ \\/ __/ / / / / /${C_R}"
    say "${C_P}${C_B}/ /___/ /_/ / /_/ / /_/ / /_/ /  __/ /___/ /_/ / ${C_R}"
    say "${C_P}${C_B}\\____/\\__,_/\\__, /\\__,_/_.___/\\___/_____/\\___/  ${C_R}"
    say "${C_P}${C_B}            /____/   visualizer + equalizer DSP${C_R}"
    say "${C_D}                     by CayberMods${C_R}"
    say ""
}

# --------------------------------------------------------------- cek deps --
missing_apt=()
have_apt=0
command -v apt-get >/dev/null 2>&1 && have_apt=1

check_deps() {
    say "${C_B}[1/6]${C_R} Cek dependensi..."

    command -v python3 >/dev/null 2>&1 || die "python3 tidak ditemukan."
    ok "python3 $(python3 -c 'import sys;print("%d.%d"%sys.version_info[:2])')"

    if python3 -c 'import numpy' >/dev/null 2>&1; then
        ok "numpy"
    else
        warn "numpy belum ada"
        missing_apt+=("python3-numpy")
    fi

    if python3 -c 'import gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk' >/dev/null 2>&1; then
        ok "GTK3 (python3-gi)"
    else
        warn "python3-gi / GTK3 belum ada"
        missing_apt+=("python3-gi" "gir1.2-gtk-3.0")
    fi

    if command -v parec >/dev/null 2>&1 && command -v pactl >/dev/null 2>&1; then
        ok "parec + pactl (PulseAudio/PipeWire)"
    else
        warn "parec/pactl belum ada"
        missing_apt+=("pulseaudio-utils")
    fi

    if command -v pipewire >/dev/null 2>&1; then
        ok "pipewire ($(pipewire --version 2>/dev/null | tail -1))"
    else
        warn "pipewire belum ada (wajib untuk mode DSP)"
        missing_apt+=("pipewire")
    fi

    if [ ${#missing_apt[@]} -gt 0 ]; then
        say ""
        say "  Paket yang perlu dipasang: ${C_Y}${missing_apt[*]}${C_R}"
        if [ "$have_apt" = 1 ] && ask "Pasang sekarang dengan sudo?"; then
            sudo apt-get update -qq || true
            sudo apt-get install -y "${missing_apt[@]}" || die "Instalasi paket gagal."
            ok "dependensi terpasang"
        else
            die "Pasang manual: sudo apt install ${missing_apt[*]}"
        fi
    fi
}

# --------------------------------------------------------------- install --
install_files() {
    say ""
    say "${C_B}[2/6]${C_R} Menyalin program..."
    mkdir -p "$BIN_DIR" "$LIB_DIR" "$ICON_DIR" "$APPS_DIR" "$AUTOSTART_DIR" \
             "$CFG_DIR" "$SYSTEMD_USER_DIR"

    # hentikan layanan DSP versi lama sebelum biner diganti
    if command -v systemctl >/dev/null 2>&1; then
        systemctl --user stop cayber-eq-dsp.service >/dev/null 2>&1 || true
    fi

    install -m 755 "$SRC/bin/cayber-eq"          "$BIN_DIR/cayber-eq"
    install -m 755 "$SRC/bin/cayber-eq-toggle"   "$BIN_DIR/cayber-eq-toggle"
    install -m 755 "$SRC/bin/cayber-eq-settings" "$BIN_DIR/cayber-eq-settings"
    install -m 755 "$SRC/bin/cayber-eq-dsp"      "$BIN_DIR/cayber-eq-dsp"
    install -m 644 "$SRC/lib/cayber_eq_config.py" "$LIB_DIR/cayber_eq_config.py"
    ok "~/.local/bin/cayber-eq{,-toggle,-settings,-dsp}"

    # --- layanan systemd user untuk filter-chain DSP ---
    cat > "$DSP_SERVICE" <<EOF
[Unit]
Description=CayberEQ DSP (PipeWire filter-chain)
After=pipewire.service wireplumber.service
Wants=pipewire.service

[Service]
Type=simple
Environment=PIPEWIRE_CONFIG_DIR=$CFG_DIR
ExecStart=$PIPEWIRE_BIN -c filter-chain.conf
Restart=no

[Install]
WantedBy=default.target
EOF
    if command -v systemctl >/dev/null 2>&1; then
        systemctl --user daemon-reload >/dev/null 2>&1 || true
        ok "layanan user: cayber-eq-dsp.service"
    else
        warn "systemctl tidak ada - DSP akan dijalankan manual oleh toggle"
    fi

    install -m 644 "$SRC/assets/icon-on.png"  "$ICON_DIR/cayber-eq-on.png"
    install -m 644 "$SRC/assets/icon-off.png" "$ICON_DIR/cayber-eq-off.png"
    install -m 644 "$SRC/assets/icon-settings.png" "$ICON_DIR/cayber-eq-settings.png"
    ok "ikon aplikasi"

    cat > "$APPS_DIR/cayber-eq-settings.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=CayberEQ Settings
Comment=Atur visualizer dan equalizer DSP
Exec=$BIN_DIR/cayber-eq-settings
Icon=$ICON_DIR/cayber-eq-settings.png
Terminal=false
Categories=AudioVideo;Settings;
Keywords=equalizer;audio;spectrum;caybereq;
StartupNotify=true
EOF
    chmod +x "$APPS_DIR/cayber-eq-settings.desktop"
    ok "menu aplikasi: CayberEQ Settings"
}

# ----------------------------------------------------------------- config --
write_config() {
    say ""
    say "${C_B}[3/6]${C_R} Menyiapkan konfigurasi..."

    if [ -f "$CFG_FILE" ]; then
        ok "config lama dipertahankan: $CFG_FILE"
        return
    fi

    # deteksi resolusi layar (fallback 1366x768)
    local geom w h
    geom="$(xrandr --query 2>/dev/null | awk '/ connected /{print $3; exit}')"
    w="${geom%%x*}"; h="${geom##*x}"
    case "$w" in ''|*[!0-9]*) w=1366 ;; esac
    case "$h" in ''|*[!0-9]*) h=768 ;; esac

    local eq_h=90
    local eq_y=$((h - eq_h))

    cat > "$CFG_FILE" <<EOF
# CayberEQ configuration
# Ubah lewat GUI: cayber-eq-settings   (atau edit manual di sini)

# --- Tampilan ---
BARS=64
GAP=3
WIDTH=$w
HEIGHT=$eq_h
X=0
Y=$eq_y
MIN_HEIGHT=2
OPACITY=0.92

# --- Animasi & sensitivitas ---
FPS=20
SENSITIVITY=48
FREQ_MIN=60
FREQ_MAX=10000

# --- Warna ---
COLOR_BOTTOM=#BD00FF
COLOR_TOP=#FF4FD8

# --- Perilaku ---
FULL_WIDTH=1
STICK_BOTTOM=1

# --- Mode ---
MODE=visual
EQ_VISUAL=1

# --- Equalizer DSP (10 band) ---
PREAMP=-3
EQ_GAIN_31=0
EQ_GAIN_62=0
EQ_GAIN_125=0
EQ_GAIN_250=0
EQ_GAIN_500=0
EQ_GAIN_1000=0
EQ_GAIN_2000=0
EQ_GAIN_4000=0
EQ_GAIN_8000=0
EQ_GAIN_16000=0
EOF
    ok "config baru: $CFG_FILE (layar ${w}x${h})"
}

# --------------------------------------------------------------- autostart --
write_autostart() {
    say ""
    say "${C_B}[4/6]${C_R} Mendaftarkan autostart..."
    cat > "$AUTOSTART_DIR/cayber-eq.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=CayberEQ
Comment=Equalizer desktop ringan
Exec=sh -c 'sleep 15; [ -f "\$HOME/.cache/cayber-eq/disabled" ] || exec env CAYBER_EQ_QUIET=1 "$BIN_DIR/cayber-eq-toggle" on'
Icon=$ICON_DIR/cayber-eq-on.png
Terminal=false
X-GNOME-Autostart-enabled=true
X-XFCE-Autostart-Override=true
EOF
    chmod +x "$AUTOSTART_DIR/cayber-eq.desktop"
    ok "~/.config/autostart/cayber-eq.desktop"
}

# ------------------------------------------------------------ tombol desktop --
write_desktop_button() {
    say ""
    say "${C_B}[5/6]${C_R} Membuat tombol ON/OFF di desktop..."
    mkdir -p "$DESKTOP_DIR"
    CAYBER_EQ_LAUNCHER="$DESKTOP_DIR/CayberEQ.desktop" \
        "$BIN_DIR/cayber-eq-toggle" launcher >/dev/null 2>&1 || true
    ok "$DESKTOP_DIR/CayberEQ.desktop"
}

# ------------------------------------------------------------- migrasi lama --
migrate_old() {
    # versi lama (desktop-eq) -> hentikan & pindahkan
    if [ -f "$HOME/.local/bin/desktop-eq" ] || \
       [ -f "$HOME/.local/bin/desktop-eq-toggle" ]; then
        pkill -f '^python3 .*/desktop-eq$' 2>/dev/null || true
        for f in desktop-eq desktop-eq-toggle; do
            [ -f "$HOME/.local/bin/$f" ] && \
                mv -f "$HOME/.local/bin/$f" "$HOME/.local/bin/$f.bak"
        done
        rm -f "$HOME/.config/autostart/desktop-eq.desktop"
        rm -f "$DESKTOP_DIR/equalizer.desktop" \
              "$DESKTOP_DIR/equalizer.desktop.bak"
        rm -f "$ICON_DIR"/desktop-eq-*.png
        ok "setup lama (desktop-eq) dimigrasikan"
    fi
}

# ------------------------------------------------------------------- start --
start_now() {
    say ""
    say "${C_B}[6/6]${C_R} Menjalankan..."
    if [ "$NO_START" = 1 ]; then
        warn "dilewati (--no-start)"
        return
    fi
    pkill -f '^python3 .*/cayber-eq$' 2>/dev/null || true
    sleep 0.5
    CAYBER_EQ_LAUNCHER="$DESKTOP_DIR/CayberEQ.desktop" "$BIN_DIR/cayber-eq-toggle" on >/dev/null 2>&1 || true
    sleep 1
    local mode
    mode="$(sed -n 's/^MODE=//p' "$CFG_FILE" 2>/dev/null | tail -n1)"
    [ -n "$mode" ] || mode=visual
    if [ "$("$BIN_DIR/cayber-eq-toggle" status 2>/dev/null)" = "ON" ]; then
        ok "CayberEQ berjalan (mode: $mode)"
    else
        warn "gagal start otomatis - coba: cayber-eq-toggle on"
    fi
}

summary() {
    say ""
    say "${C_G}${C_B}Selesai!${C_R} CayberEQ siap dipakai."
    say ""
    say "  ${C_B}Tombol desktop${C_R}   : klik ikon ${C_P}CayberEQ ON/OFF${C_R}"
    say "  ${C_B}Pengaturan${C_R}       : cayber-eq-settings   (menu: CayberEQ Settings)"
    say "  ${C_B}Terminal${C_R}         : cayber-eq-toggle [on|off|toggle|restart|status]"
    say "  ${C_B}Config${C_R}           : $CFG_FILE"
    say ""
    say "  ${C_B}Dua mode${C_R}:"
    say "    ${C_P}Visualizer${C_R}     - spektrum ringan, tidak mengubah suara."
    say "    ${C_P}Equalizer DSP${C_R}  - 10 band sungguhan lewat PipeWire filter-chain."
    say "    Pilih di CayberEQ Settings > Mode."
    say ""
    say "  ${C_D}Autostart aktif - setelah login CayberEQ menyala sendiri."
    say "  Kalau tombol dibiarkan OFF, saat login tetap OFF.${C_R}"
    say ""
}

# ------------------------------------------------------------------- main ---
banner
check_deps
install_files
write_config
write_autostart
migrate_old
write_desktop_button
start_now
summary
