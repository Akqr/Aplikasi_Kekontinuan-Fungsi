"""Hiasan: gambar geometri (terinspirasi Elements karya Euclid), rumus, dan splash."""
import base64
import io
import math
from functools import lru_cache

import numpy as np
import streamlit as st
from PIL import Image

TINTA = "#5b6b82"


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
    '<path d="M100 75 Q135 110 175 30"/><circle cx="100" cy="75" r="4" fill="#5b6b82"/>'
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
    gambar[..., :3] = (60, 76, 104)
    gambar[..., 3] = (pekat * 255).astype(np.uint8)  # latar tembus pandang
    wadah = io.BytesIO()
    Image.fromarray(gambar, "RGBA").save(wadah, format="PNG")
    return "data:image/png;base64," + base64.b64encode(wadah.getvalue()).decode()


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
h1, h2, h3, h4 {font-family:'Crimson Pro', Georgia, serif !important; color:#16324f;}
.spanduk {background:linear-gradient(120deg,#16324f,#2f6690); color:white; border-radius:18px;
  padding:22px 28px; box-shadow:0 10px 28px rgba(22,50,79,.28); margin-bottom:8px;}
.spanduk .judul {font-family:'Crimson Pro', Georgia, serif; font-size:2.3rem; font-weight:700;
  line-height:1.15;}
.spanduk .sub {opacity:.85; margin-top:4px;}
.st-key-kartu_input, .st-key-kartu_hasil, .st-key-kartu_cara {background:rgba(255,255,255,.93);
  border:1px solid #d8dee8; border-top:4px solid #2f6690; border-radius:16px; padding:18px;
  box-shadow:0 6px 20px rgba(22,50,79,.10);}
.stButton button {border-radius:999px; transition:transform .15s, box-shadow .15s;}
.stButton button:hover {transform:translateY(-2px); box-shadow:0 5px 12px rgba(22,50,79,.22);}
.hiasan {position:fixed; inset:0; pointer-events:none; overflow:hidden; z-index:0;
  -webkit-mask-image:radial-gradient(ellipse at center, rgba(0,0,0,.35) 25%, #000 85%);
  mask-image:radial-gradient(ellipse at center, rgba(0,0,0,.35) 25%, #000 85%);
  animation:hadir 2s ease both;}
@keyframes hadir {from {opacity:0;} to {opacity:1;}}
.hiasan img {position:absolute; opacity:.3; mix-blend-mode:multiply;
  animation:melayang ease-in-out infinite alternate;}
/* kartu berada di depan hiasan */
.spanduk, .st-key-kartu_input, .st-key-kartu_hasil, .st-key-kartu_cara {position:relative; z-index:1;}
/* panel cara ikut menempel di layar saat halaman digulir */
@media (min-width:700px) {
  [data-testid="stColumn"]:has(.st-key-kartu_cara) {position:sticky; top:64px;
    align-self:flex-start; max-height:calc(100vh - 80px); overflow-y:auto; z-index:2;}}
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
    """Layar pembuka: konstruksi Euclid tergambar, lalu memudar sendiri."""
    gaya = ("<style>circle,path{stroke-dasharray:600;stroke-dashoffset:600;"
            "animation:gambar 1.3s ease forwards}path{animation-delay:.45s}"
            "text{opacity:0;animation:muncul .4s 1.1s forwards}"
            "@keyframes gambar{to{stroke-dashoffset:0}}@keyframes muncul{to{opacity:1}}"
            f"/* {nomor} */</style>")
    utama = _svg(PROPOSISI_1, 220, gaya=gaya)
    sekitar = "".join(
        f'<img src="{src}" alt="" style="position:absolute;left:{x}%;top:{y}%;width:{w}px;opacity:.35">'
        for src, x, y, w, _, _ in BENDA)
    anim = f"pudar{nomor}"  # nama baru agar animasi diulang setiap kali muncul
    st.markdown(
        f"<style>@keyframes {anim}{{0%,75%{{opacity:1;visibility:visible}}"
        "100%{opacity:0;visibility:hidden}}</style>"
        '<div style="position:fixed;inset:0;z-index:1000000;background:#fbfaf6;display:flex;'
        "flex-direction:column;align-items:center;justify-content:center;pointer-events:none;"
        f'animation:{anim} 2.2s forwards">{sekitar}'
        f'<img src="{utama}" alt="" style="width:260px;position:relative">'
        '<div style="font-family:Georgia,serif;font-size:1.6rem;color:#16324f;position:relative">'
        f"{judul}</div></div>",
        unsafe_allow_html=True)