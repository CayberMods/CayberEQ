#!/usr/bin/env python3
import os

LANGUAGES = ('auto', 'id', 'en')
_LANG = 'en'

ID = {
    'Visualizer + equalizer DSP - by CayberMods':
        'Visualizer + equalizer DSP - oleh CayberMods',
    'Equalizer active': 'Equalizer aktif',
    'Spectrum visualizer (lightweight)':
        'Visualizer spektrum (ringan)',
    'Active mode': 'Mode aktif',
    'The visualizer only draws bars; DSP actually changes the sound.':
        'Visualizer hanya menggambar bar; DSP benar-benar mengubah suara.',
    'DSP mode uses a 10-band filter-chain. All audio going to the main '
    'output passes through the equalizer.':
        'Mode DSP memakai filter-chain 10 band. Semua audio yang menuju '
        'output utama akan melewati equalizer.',
    'Show the visualizer in EQ mode too':
        'Tampilkan visualizer juga saat mode EQ',
    'Turn this off to save CPU while using DSP.':
        'Matikan kalau ingin menghemat CPU saat memakai DSP.',
    'Visualizer': 'Visualizer',
    'Equalizer DSP (10 band)': 'Equalizer DSP (10 band)',
    'Equalizer DSP (PipeWire filter-chain)':
        'Equalizer DSP (PipeWire filter-chain)',
    'Preamp (dB)': 'Preamp (dB)',
    'Lower the preamp when boosting bass/treble to avoid clipping.':
        'Turunkan preamp kalau bass/treble dinaikkan supaya tidak clipping.',
    'EQ preset': 'Preset EQ',
    'Quick presets; move a slider to switch to Custom.':
        'Preset cepat; geser slider untuk mode Kustom.',
    'Custom': 'Kustom',
    'Reset flat': 'Reset flat',
    'Redetect output': 'Deteksi ulang output',
    'Use after changing output (HDMI, headphones, Bluetooth).':
        'Pakai setelah mengganti output (HDMI, headphone, Bluetooth).',
    'Output: (checking...)': 'Output: (memeriksa...)',
    'Output: ': 'Output: ',
    'Output: (not detected yet)': 'Output: (belum terdeteksi)',
    'Appearance': 'Tampilan',
    'Number of bars': 'Jumlah batang',
    'More bars = more detail, slightly more CPU':
        'Makin banyak = makin detail, CPU sedikit naik',
    'Height (px)': 'Tinggi (px)',
    'Equalizer window height': 'Tinggi window equalizer',
    'Bar spacing': 'Jarak antar batang',
    '0 = bars touch each other': '0 = batang menempel',
    'Minimum height': 'Tinggi minimum',
    'Thin line when there is no sound': 'Garis tipis saat tidak ada suara',
    'Opacity (%)': 'Opasitas (%)',
    'Bar transparency': 'Transparansi batang',
    'Full width': 'Selebar layar',
    'Automatically follow the monitor width':
        'Otomatis mengikuti lebar monitor',
    'Width (px)': 'Lebar (px)',
    'Active when "Full width" is off':
        'Aktif kalau "Selebar layar" dimatikan',
    'X position': 'Posisi X',
    'Distance from the left edge': 'Jarak dari kiri layar',
    'Stick to bottom': 'Mentok dasar layar',
    'Automatically attach to the bottom': 'Otomatis menempel di bawah',
    'Y position': 'Posisi Y',
    'Distance from the top edge': 'Jarak dari atas layar',
    'Animation & sensitivity': 'Animasi & sensitivitas',
    'FPS': 'FPS',
    'Higher = smoother, more CPU': 'Makin tinggi makin halus, CPU naik',
    'Sensitivity (dB)': 'Sensitivitas (dB)',
    'Lower = more sensitive (bars rise higher at quiet volume)':
        'Kecil = lebih sensitif (bar lebih tinggi saat volume pelan)',
    'Colors': 'Warna',
    'Preset': 'Preset',
    'Base color': 'Warna dasar',
    'Color of the bottom of the bars': 'Warna bagian bawah batang',
    'Tip color': 'Warna ujung',
    'Color of the top of the bars': 'Warna bagian atas batang',
    'Behavior': 'Perilaku',
    'Start automatically at login': 'Jalankan otomatis saat login',
    'Advanced (frequency range)': 'Lanjutan (rentang frekuensi)',
    'Start frequency (Hz)': 'Frekuensi awal (Hz)',
    'Left edge of the spectrum': 'Batas kiri spektrum',
    'End frequency (Hz)': 'Frekuensi akhir (Hz)',
    'Right edge of the spectrum': 'Batas kanan spektrum',
    'Default': 'Default',
    'Play sample': 'Putar contoh',
    'Play a test tone to see the bars move':
        'Putar nada contoh untuk melihat bar bergerak',
    'Save & Apply': 'Simpan & Terapkan',
    'Close': 'Tutup',
    '● Running': '● Berjalan',
    '● Off': '● Mati',
    'Language': 'Bahasa',
    'Interface language': 'Bahasa antarmuka',
    'Automatic (system)': 'Otomatis (sistem)',
    'Indonesian': 'Indonesia',
    'English': 'Inggris',
    'Language changes take effect after restarting the apps.':
        'Perubahan bahasa berlaku setelah aplikasi dijalankan ulang.',
    'Flat': 'Datar',
    'Vocal': 'Vokal',
    'Sweet (purple-pink)': 'Sweet (ungu-pink)',
    'Neon (green-cyan)': 'Neon (hijau-cyan)',
    'Ice (blue-lavender)': 'Ice (biru-lavender)',
    'Fire (red-yellow)': 'Fire (merah-kuning)',
    'Matrix (green)': 'Matrix (hijau)',
    'Mono (white-gray)': 'Mono (putih-abu)',
    'Failed to start DSP; check the PipeWire log':
        'Gagal menyalakan DSP; cek log PipeWire',
    'Equalizer DSP turned on': 'Equalizer DSP dinyalakan',
    'Visualizer turned on': 'Visualizer dinyalakan',
    'CayberEQ turned off': 'CayberEQ dimatikan',
    'Configure the CayberEQ visualizer and equalizer':
        'Atur visualizer dan equalizer CayberEQ',
    'CayberEQ ON': 'CayberEQ ON',
    'CayberEQ OFF': 'CayberEQ OFF',
    'Click to turn CayberEQ off': 'Klik untuk mematikan CayberEQ',
    'Click to turn CayberEQ on': 'Klik untuk menyalakan CayberEQ',
    'CayberEQ: ON (%s)': 'CayberEQ: ON (%s)',
    'CayberEQ: failed to start DSP': 'CayberEQ: gagal menyalakan DSP',
    'CayberEQ: OFF': 'CayberEQ: OFF',
    'CayberEQ: config saved (status OFF)':
        'CayberEQ: config disimpan (status OFF)',
    'CayberEQ: config applied (%s)': 'CayberEQ: config diterapkan (%s)',
    'CayberEQ: failed to apply config':
        'CayberEQ: gagal menerapkan config',
    'CayberEQ: no usable hardware sink.':
        'CayberEQ: tidak ada sink hardware yang bisa dipakai.',
    'Usage: cayber-eq-dsp {generate|target|reset-target|restore|sink}':
        'Pemakaian: cayber-eq-dsp '
        '{generate|target|reset-target|restore|sink}',
    'CayberEQ is already running.': 'CayberEQ sudah berjalan.',
    'Mode': 'Mode',
    'Animation & sensitivity': 'Animasi & sensitivitas',
    'Equalizer (DSP)': 'Equalizer (DSP)',
}

def detect_language():
    for var in ('CAYBER_EQ_LANG', 'LANGUAGE', 'LC_ALL', 'LC_MESSAGES',
                'LANG'):
        value = os.environ.get(var, '')
        if not value:
            continue
        code = value.split(':')[0].split('.')[0].split('_')[0].lower()
        if code.startswith('id'):
            return 'id'
        if code.startswith('en'):
            return 'en'
    return 'en'

def set_language(value='auto'):
    global _LANG
    value = str(value or 'auto').strip().lower()
    if value.startswith('id'):
        _LANG = 'id'
    elif value.startswith('en'):
        _LANG = 'en'
    else:
        _LANG = detect_language()
    return _LANG

def get_language():
    return _LANG

def _(text):
    if _LANG == 'id':
        return ID.get(text, text)
    return text
