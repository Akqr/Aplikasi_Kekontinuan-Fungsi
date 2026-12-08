"""Hiasan: gambar geometri (terinspirasi Elements karya Euclid), rumus, dan splash."""
import base64
import io
import math
from functools import lru_cache

import numpy as np
import streamlit as st
from PIL import Image, ImageDraw

TINTA = "#6B7F99"


def _svg(isi, lebar=200, tinggi=200, gaya=""):
    """Bungkus bentuk SVG menjadi alamat gambar yang bisa dipakai di <img>."""
    kode = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" '
            f'width="{lebar}" height="{tinggi}" fill="none" stroke="{TINTA}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{gaya}{isi}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(kode.encode()).decode()


def _huruf(x, y, teks, ukuran=15):
    return (f'<text x="{x}" y="{y}" fill="{TINTA}" stroke="none" font-size="{ukuran}" '
            f'font-family="Georgia, serif" font-style="italic" text-anchor="middle">{teks}</text>')


def _rumus(teks, lebar=240, ukuran=26):
    return _svg(_huruf(lebar / 2, 34, teks, ukuran), lebar, 50)


# Buku I, Proposisi 1: segitiga sama sisi dari dua lingkaran
PROPOSISI_1 = (
    '<circle cx="80" cy="100" r="60"/><circle cx="140" cy="100" r="60"/>'
    '<path d="M80 100 L140 100 L110 48 Z"/>'
    + _huruf(70, 116, "A") + _huruf(150, 116, "B") + _huruf(110, 38, "Γ"))

# Buku I, Proposisi 47: teorema Pythagoras (segitiga 3-4-5)
PROPOSISI_47 = (
    '<path d="M70 120 L145 120 L97 84 Z"/>'
    '<path d="M70 120 H145 V195 H70 Z"/>'
    '<path d="M70 120 L97 84 L61 57 L34 93 Z"/>'
    '<path d="M97 84 L145 120 L181 72 L133 36 Z"/>'
    '<path d="M97 84 V195" stroke-dasharray="5 5"/>')

# Buku III: sudut di dalam lingkaran dan garis singgung
LINGKARAN = (
    '<circle cx="100" cy="95" r="65"/><path d="M20 160 H180"/>'
    '<path d="M44 128 L100 30 L156 128 Z"/><path d="M44 128 L100 95 L156 128"/>'
    '<circle cx="100" cy="95" r="2.5"/>' + _huruf(100, 20, "A") + _huruf(112, 92, "O"))

KUBUS = (
    '<path d="M40 70 H130 V160 H40 Z"/><path d="M75 35 H165 V125"/>'
    '<path d="M40 70 L75 35 M130 70 L165 35 M130 160 L165 125"/>'
    '<path d="M75 35 V125 H165 M40 160 L75 125" stroke-dasharray="5 5"/>')

LIMAS = (
    '<path d="M100 25 L35 140 L125 170 Z"/><path d="M100 25 L175 120 L125 170"/>'
    '<path d="M35 140 L175 120" stroke-dasharray="5 5"/>')

PARABOLA = (
    '<path d="M20 160 H185 M60 185 V20"/><path d="M178 155 L185 160 L178 165 M55 27 L60 20 L65 27"/>'
    '<path d="M25 150 L100 115"/><circle cx="100" cy="115" r="4"/>'
    '<path d="M100 75 Q135 110 175 30"/><circle cx="100" cy="75" r="4" fill="#6B7F99"/>'
    '<path d="M100 75 V160" stroke-dasharray="4 5"/>' + _huruf(100, 178, "a"))

def _spiral():
    """Spiral logaritmik emas: jari-jari membesar phi kali tiap seperempat putaran."""
    phi = (1 + 5 ** 0.5) / 2
    titik = []
    for i in range(0, 361):
        sudut = i / 360 * 7 * math.pi
        jari = 95 * phi ** ((sudut - 7 * math.pi) / (math.pi / 2) * 0.55)
        titik.append(f"{100 + jari * math.cos(sudut):.1f},{100 + jari * math.sin(sudut):.1f}")
    return _svg(f'<polyline points="{" ".join(titik)}"/>')


def _sierpinski(a, b, c, tingkat):
    """Fraktal segitiga Sierpinski, dibuat dengan fungsi rekursif."""
    if tingkat == 0:
        return f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]} L{c[0]} {c[1]} Z" stroke-width="1"/>'
    tengah = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
    ab, bc, ca = tengah(a, b), tengah(b, c), tengah(c, a)
    return (_sierpinski(a, ab, ca, tingkat - 1) + _sierpinski(ab, b, bc, tingkat - 1)
            + _sierpinski(ca, bc, c, tingkat - 1))


def _koch(a, b, tingkat):
    """Titik-titik kurva Koch dari a ke b (a dan b berupa bilangan kompleks)."""
    if tingkat == 0:
        return [a]
    d = (b - a) / 3
    p1, p3 = a + d, a + 2 * d
    p2 = p1 + d * complex(0.5, -math.sqrt(3) / 2)
    return [t for u, v in ((a, p1), (p1, p2), (p2, p3), (p3, b))
            for t in _koch(u, v, tingkat - 1)]


def _kepingan():
    sudut = [complex(25, 60), complex(175, 60), complex(100, 190)]
    titik = []
    for i in range(3):
        titik += _koch(sudut[i], sudut[(i + 1) % 3], 3)
    daftar = " ".join(f"{t.real:.1f},{t.imag:.1f}" for t in titik)
    return _svg(f'<polygon points="{daftar}" stroke-width="1.2"/>', 200, 210)


@lru_cache(maxsize=1)
def _mandelbrot(lebar=360, tinggi=300, ulang=60):
    """Himpunan Mandelbrot: ulangi z = z² + c, lalu lihat titik mana yang tidak lari."""
    x = np.linspace(-2.2, 0.8, lebar)
    y = np.linspace(-1.25, 1.25, tinggi)
    c = x[None, :] + 1j * y[:, None]
    z = np.zeros_like(c)
    hitung = np.zeros(c.shape)
    for _ in range(ulang):
        aktif = np.abs(z) <= 2
        z[aktif] = z[aktif] ** 2 + c[aktif]
        hitung += aktif
    pekat = np.clip((hitung - 3) / (ulang - 3), 0, 1) ** 0.5
    gambar = np.zeros((tinggi, lebar, 4), dtype=np.uint8)
    gambar[..., :3] = (107, 127, 153)
    gambar[..., 3] = (pekat * 255).astype(np.uint8)  # latar tembus pandang
    wadah = io.BytesIO()
    Image.fromarray(gambar, "RGBA").save(wadah, format="PNG")
    return "data:image/png;base64," + base64.b64encode(wadah.getvalue()).decode()


def _svg_splash(nomor):
    """Splash: dua barisan titik bergelombang dari kiri dan kanan bertemu di satu titik (x = a),
    lalu muncul syarat kontinu."""
    gaya = (
        "<style>"
        ".d{opacity:0;transform-box:fill-box;transform-origin:center;"
        "animation:timbul .35s ease-out forwards}"
        "@keyframes timbul{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}"
        ".cincin{transform-box:fill-box;transform-origin:center;opacity:0;"
        "animation:denyut 1.1s 1.7s ease-out infinite}"
        "@keyframes denyut{0%{opacity:.8;transform:scale(.6)}100%{opacity:0;transform:scale(2.6)}}"
        ".rumus{opacity:0;animation:tampak .5s 1.8s forwards}"
        "@keyframes tampak{to{opacity:1}}"
        f"</style><!-- splash {nomor} -->")  # komentar ini membuat gambar dimuat ulang tiap kali
    cx, cy, banyak = 230, 80, 42
    titik = ""
    for i in range(banyak):
        u = i / (banyak - 1)               # 0 di ujung luar, 1 di titik temu
        redam = (1 - u) ** 0.9             # gelombang mengecil saat mendekati titik temu
        gelombang = 36 * redam * math.sin(2 * math.pi * 3 * u)
        jeda = 0.05 + i * 0.034
        for arah, warna in ((-1, TINTA), (1, "#1F3A5F")):
            x = cx + arah * 210 * (1 - u)
            y = cy - arah * gelombang      # sisi kanan bergelombang berlawanan dengan sisi kiri
            titik += (f'<circle class="d" style="animation-delay:{jeda:.2f}s" cx="{x:.1f}" '
                      f'cy="{y:.1f}" r="2.8" fill="{warna}" stroke="none"/>')
    titik += ('<circle class="d" style="animation-delay:1.55s" cx="230" cy="80" r="7" '
              'fill="#C8861A" stroke="none"/>'
              '<circle class="cincin" cx="230" cy="80" r="10" stroke="#C8861A" stroke-width="2.5"/>')
    teks = (
        _huruf(230, 142, "Syarat kontinu di x = a", 15).replace("<text", '<text class="rumus"')
        + '<text class="rumus" x="230" y="178" fill="#1F3A5F" stroke="none" font-size="21" '
          'font-family="Georgia, serif" font-style="italic" text-anchor="middle">lim'
          '<tspan font-size="14" dy="6">x→a⁻</tspan><tspan dy="-6"> f(x) = lim</tspan>'
          '<tspan font-size="14" dy="6">x→a⁺</tspan><tspan dy="-6"> f(x) = f(a)</tspan></text>')
    return _svg(titik + teks, 460, 195, gaya)


@lru_cache(maxsize=1)
def ikon():
    """Ikon tab browser: grafik fungsi potongan (garis lalu lengkung) dengan titik sambung emas."""
    skala, ukuran = 4, 128
    b = ukuran * skala
    gambar = Image.new("RGBA", (b, b), (0, 0, 0, 0))
    pena = ImageDraw.Draw(gambar)
    pena.rounded_rectangle([0, 0, b - 1, b - 1], radius=b // 5, fill="#FBFAF6")
    tebal = int(b * 0.055)
    # sumbu x dan y
    pena.line([(0.17 * b, 0.13 * b), (0.17 * b, 0.83 * b), (0.88 * b, 0.83 * b)],
              fill="#6B7F99", width=tebal, joint="curve")
    # bagian kiri: garis lurus naik. bagian kanan: lengkung yang makin curam
    kiri = [(0.25 * b, 0.72 * b), (0.52 * b, 0.50 * b)]
    kanan = [((0.52 + 0.32 * t) * b, (0.50 - 0.30 * t * t) * b) for t in
             [n / 30 for n in range(31)]]
    pena.line(kiri + kanan, fill="#1F3A5F", width=tebal + 4, joint="curve")
    jari = 0.085 * b
    pena.ellipse([0.52 * b - jari, 0.50 * b - jari, 0.52 * b + jari, 0.50 * b + jari],
                 fill="#C8861A", outline="#FBFAF6", width=int(b * 0.02))
    return gambar.resize((ukuran, ukuran), Image.LANCZOS)


# (gambar, kiri %, atas %, lebar px, lama gerak detik, jeda detik)
BENDA = [
    (_svg(PROPOSISI_1, 210), 1, 10, 170, 19, 0),
    (_svg(PROPOSISI_47, 220, 210), 84, 8, 175, 23, -6),
    (_svg(LINGKARAN), 2, 62, 150, 27, -11),
    (_svg(KUBUS), 87, 55, 120, 17, -3),
    (_svg(LIMAS), 44, 80, 105, 21, -9),
    (_svg(PARABOLA), 72, 76, 160, 25, -14),
    (_rumus("lim f(x) = f(a)"), 27, 5, 210, 22, -2),
    (_rumus("a² + b² = c²", 200), 8, 43, 160, 18, -8),
    (_rumus("rx² + sx + t", 200), 78, 38, 160, 24, -12),
    (_rumus("∫ f(x) dx", 160), 20, 85, 130, 20, -5),
    (_rumus("π", 60, 38), 62, 14, 50, 16, -7),
    (_mandelbrot(), 1, 76, 210, 31, -4),
    (_spiral(), 88, 72, 150, 29, -13),
    (_svg(_sierpinski((100, 20), (15, 170), (185, 170), 4)), 14, 24, 105, 26, -6),
    (_kepingan(), 70, 20, 95, 33, -17),
    (_rumus("∑", 60, 38), 95, 33, 50, 26, -1),
    (_rumus("x → a⁻", 120), 56, 91, 105, 15, -4),
    (_rumus("x → a⁺", 120), 66, 2, 105, 28, -10),
]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Crimson+Pro:ital,wght@0,500;0,700;1,500&display=swap');
.stApp {background-color:#fbfaf6;
  background-image:linear-gradient(rgba(31,78,121,.07) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(31,78,121,.07) 1px, transparent 1px);
  background-size:28px 28px;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stToolbarActions"] {display:none !important;}
[data-testid="stMainMenu"] {display:none !important;}
[data-testid="stAppDeployButton"] {display:none !important;}
[class*="viewerBadge"] {display:none !important;}
h1, h2, h3, h4 {font-family:'Crimson Pro', Georgia, serif !important; color:#1F3A5F;}
.judul-halaman {font-family:'Crimson Pro', Georgia, serif; font-size:2.1rem; font-weight:700;
  color:#1F3A5F; border-bottom:2px solid #C8861A; display:inline-block; line-height:1.3;}
.block-container {padding-top:3rem; padding-bottom:5rem; min-height:105vh;}
html, body, .stMain, [data-testid="stMain"], [data-testid="stAppViewContainer"] {overflow-anchor:none; scroll-behavior:auto !important;}
html {scrollbar-gutter:stable;}
.st-key-kartu_input, .st-key-kartu_hasil, .st-key-kartu_cara, .st-key-kartu_grafik,
.st-key-kartu_tabel {background:rgba(255,253,248,.94); border:1px solid #D9D6CB;
  border-radius:14px; padding:14px; box-shadow:0 4px 14px rgba(31,58,95,.08);}
.stButton button {border-radius:999px; transition:transform .15s, box-shadow .15s;}
.stButton button:hover {transform:translateY(-2px); box-shadow:0 5px 12px rgba(31,58,95,.2);}
.status {border-radius:10px; padding:12px 14px; margin-bottom:10px; border-left:5px solid;}
.status.ya {background:#E8F0E6; border-color:#4F7A52; color:#2F4F32;}
.status.tidak {background:#F6E7E3; border-color:#A8493B; color:#6E2F26;}
/* kartu grafik dan tabel dibuat sama tinggi */
.st-key-kartu_grafik, .st-key-kartu_tabel {height:420px; overflow:hidden;}
.st-key-kartu_grafik {display:flex; flex-direction:column; justify-content:center;}
.st-key-kartu_grafik img {width:100%; height:380px; object-fit:contain;}
.tabel-nilai {width:100%; height:340px; border-collapse:collapse; text-align:center;}
.tabel-nilai th {background:#1F3A5F; color:#FFFDF8; font-weight:600; height:40px;}
.tabel-nilai td, .tabel-nilai th {padding:0 8px; border-bottom:1px solid #E6E2D6;}
.tabel-nilai tr.pisah td {border-top:2px solid #C8861A;}
.tabel-nilai tr.aktif td {background:#F6E3B4; font-weight:600;}
/* tombol layar penuh bawaan Streamlit pada gambar disembunyikan */
[data-testid="StyledFullScreenButton"], [data-testid="stImage"] button,
[data-testid="stElementToolbar"] {display:none !important;}
/* jendela bantuan buatan sendiri: panel putih solid, klik di luar panel untuk menutup */
.st-key-bantuan_luar {position:fixed; inset:0; z-index:1002; width:100% !important;}
.st-key-bantuan_luar button {position:fixed; inset:0; width:100vw; height:100vh; opacity:0;
  border:0; border-radius:0; cursor:default; transform:none !important; box-shadow:none !important;}
.st-key-bantuan_modal {position:fixed; right:24px; bottom:92px; top:auto; left:auto; transform:none;
  width:min(400px, 92vw) !important; max-height:70vh; overflow-y:auto; z-index:1003;
  background:#FFFFFF; border:1px solid #D9D6CB; border-radius:16px; padding:18px 20px;
  box-shadow:0 14px 44px rgba(31,58,95,.30);}
.hiasan {position:fixed; inset:0; pointer-events:none; overflow:hidden; z-index:0;
  -webkit-mask-image:radial-gradient(ellipse at center, rgba(0,0,0,.35) 25%, #000 85%);
  mask-image:radial-gradient(ellipse at center, rgba(0,0,0,.35) 25%, #000 85%);
  animation:hadir 2s ease both;}
@keyframes hadir {from {opacity:0;} to {opacity:1;}}
.hiasan img {position:absolute; opacity:.3; mix-blend-mode:multiply;
  animation:melayang ease-in-out infinite alternate;}
/* konten berada di depan hiasan */
.judul-halaman, [class*="st-key-kartu"] {position:relative; z-index:1;}
@keyframes melayang {
  0% {transform:translate(0,0) rotate(-5deg);}
  50% {transform:translate(18px,-16px) rotate(3deg);}
  100% {transform:translate(-14px,18px) rotate(7deg);}}
@media (max-width:700px) {.hiasan img {opacity:.12; max-width:90px;}}
@media (prefers-reduced-motion:reduce) {.hiasan img {animation:none;}}
"""


def pasang():
    """Pasang gaya halaman dan benda-benda yang melayang."""
    gambar = "".join(
        f'<img src="{src}" alt="" style="left:{x}%;top:{y}%;width:{w}px;'
        f'animation-duration:{lama}s;animation-delay:{jeda}s">'
        for src, x, y, w, lama, jeda in BENDA)
    st.markdown(f'<style>{CSS}</style><div class="hiasan">{gambar}</div>', unsafe_allow_html=True)


def splash(judul, nomor):
    """Layar pembuka: dua sisi bertemu di satu titik, lalu memudar sendiri (sekitar 3,2 detik)."""
    utama = _svg_splash(nomor)
    sekitar = "".join(
        f'<img src="{src}" alt="" style="position:absolute;left:{x}%;top:{y}%;width:{w}px;opacity:.3">'
        for src, x, y, w, _, _ in BENDA)
    anim = f"pudar{nomor}"  # nama baru agar animasi diulang setiap kali muncul
    st.markdown(
        f"<style>@keyframes {anim}{{0%,80%{{opacity:1;visibility:visible}}"
        "100%{opacity:0;visibility:hidden}}</style>"
        '<div style="position:fixed;inset:0;z-index:1000000;background:#FBFAF6;display:flex;'
        "flex-direction:column;align-items:center;justify-content:center;pointer-events:none;"
        f'animation:{anim} 3.2s forwards">{sekitar}'
        f'<img src="{utama}" alt="" style="width:min(500px,88vw);position:relative">'
        '<div style="font-family:Georgia,serif;font-size:1.5rem;color:#1F3A5F;position:relative;'
        f'margin-top:-6px">{judul}</div></div>',
        unsafe_allow_html=True)
