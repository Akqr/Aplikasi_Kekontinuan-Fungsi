from fractions import Fraction

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import grafik
import hiasan
import logika

URL_VIDEO = ""  # isi dengan link YouTube atau nama file video
BATAS = 1_000_000  # angka lebih besar dari ini ditolak

mode_cara = st.session_state.get("mode_cara", False)
st.set_page_config(
    page_title="Cek Kekontinuan Fungsi",
    page_icon="📈",
    layout="wide" if mode_cara else "centered",
)

# ---------- Nilai awal (hilang kalau halaman di-refresh) ----------
awal = {"in_p": "1", "in_q": "1", "in_r": "1", "in_s": "0", "in_t": "-1", "in_a": "2",
        "hasil": None, "pesan_error": "", "riwayat": [], "mode_cara": False,
        "langkah": 1, "halaman_bantuan": "menu", "video": False, "video_besar": False,
        "splash": "Cek Kekontinuan Fungsi", "nomor_splash": 0,
        "gulir": "", "nomor_gulir": 0}
for kunci, nilai in awal.items():
    st.session_state.setdefault(kunci, nilai)
ss = st.session_state


# ---------- Format angka ----------
def fmt(x):
    """Angka menjadi teks biasa."""
    if isinstance(x, Fraction):
        return str(x)
    if abs(x) < 1e-9:
        return "0"
    return f"{x:.10g}"


def tex(x):
    """Angka menjadi LaTeX. Angka negatif diberi kurung."""
    if isinstance(x, Fraction) and x.denominator != 1:
        tanda = "-" if x < 0 else ""
        teks = rf"{tanda}\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"
    else:
        teks = fmt(x)
    return rf"\left({teks}\right)" if x < 0 else teks


# ---------- Aksi tombol ----------
def cek():
    angka = {}
    for nama in "pqrsta":
        teks = ss[f"in_{nama}"]
        try:
            nilai = logika.ubah_ke_angka(teks)
            if abs(nilai) > BATAS:
                raise ValueError
        except (ValueError, ZeroDivisionError, OverflowError):
            ss.pesan_error = (f"Input {nama} tidak valid. Contoh: 3, 0.5, 1/2, sqrt(2). "
                              f"Batas angka: -{BATAS} sampai {BATAS}.")
            ss.hasil = None
            ss.mode_cara = False
            return
        angka[nama] = nilai

    p, q, r, s, t, a = (angka[n] for n in "pqrsta")
    kiri = logika.limit_kiri(p, q, a)
    kanan = logika.limit_kanan(r, s, t, a)
    fa = kanan  # f(a) memakai rumus bagian kanan (x >= a)
    ss.hasil = {**angka, "kiri": kiri, "kanan": kanan, "fa": fa,
                "kontinu": logika.kontinu(kiri, kanan, fa)}
    ss.pesan_error = ""
    ss.riwayat.append({**ss.hasil, "teks": {n: ss[f"in_{n}"] for n in "pqrsta"}})


def atur(kunci, nilai):
    ss[kunci] = nilai


def buka_cara():
    ss.mode_cara = True
    ss.langkah = 0  # mulai dari konsep
    ss.splash = "Lihat Cara"
    ss.gulir = ".spanduk"


def keluar_cara():
    ss.mode_cara = False
    ss.splash = "Kembali"
    ss.gulir = ".spanduk"


def pilih_langkah(nomor):
    """Ganti langkah, lalu gulir layar ke bagian yang berkaitan."""
    ss.langkah = nomor
    ss.gulir = {0: ".spanduk", 1: ".st-key-grup_kanan", 2: ".st-key-grup_kiri",
                3: ".st-key-grup_kanan", 4: ".st-key-area_grafik"}[nomor]


def gulir_ke(selektor, nomor):
    """Jalankan sedikit JavaScript untuk menggulir halaman."""
    st.html(f"""<script>
    // gulir ke-{nomor}
    setTimeout(() => {{
      const tujuan = document.querySelector("{selektor}");
      if (tujuan) tujuan.scrollIntoView({{behavior: "smooth", block: "start"}});
    }}, 350);
    </script>""", unsafe_allow_javascript=True)


# ---------- Tampilan (CSS) ----------
def pasang_css():
    # bagian yang menyala untuk tiap langkah
    sorotan = {0: [],
               1: ["grup_kanan", "grup_a"],
               2: ["grup_kiri", "grup_a", "area_tabel"],
               3: ["grup_kanan", "grup_a", "area_tabel"],
               4: ["area_grafik"]}
    css = """
    .kartu-baris {display:flex; gap:10px; flex-wrap:wrap; margin-bottom:10px;}
    .kartu {flex:1; min-width:130px; padding:12px; border:1px solid #ccc;
            border-radius:12px; text-align:center;}
    .kartu small {display:block; opacity:.7;}
    .kartu b {font-size:1.35rem; overflow-wrap:anywhere;}
    .menyala {border-color:#f59e0b !important; background:rgba(245,158,11,.12);
              animation:nyala 1.4s ease-in-out infinite;}
    @keyframes nyala {0%,100% {box-shadow:0 0 4px #f59e0b;}
                      50% {box-shadow:0 0 16px #f59e0b;}}
    .st-key-tombol_bantuan {position:fixed; right:24px; bottom:24px; z-index:1001;
                            width:auto !important;}
    .st-key-tombol_bantuan button {width:56px; height:56px; border-radius:50%;
                            box-shadow:0 4px 12px rgba(0,0,0,.25);}
    """
    if ss.mode_cara and ss.hasil and sorotan[ss.langkah]:
        pilih = ", ".join(f".st-key-{k}" for k in sorotan[ss.langkah])
        css += (f"{pilih} {{border-radius:12px; padding:8px; "
                "background:#fff4dc; animation:nyala 1.4s ease-in-out infinite;}")
    css += ".spanduk, [class*='st-key-'] {scroll-margin-top:72px;}"
    lebar = "min(640px, 90vw)" if ss.video_besar else "min(320px, 80vw)"
    css += (".st-key-miniplayer {position:fixed; right:24px; bottom:96px; z-index:1000; "
            f"width:{lebar} !important; background:white; padding:10px; border-radius:12px; "
            "box-shadow:0 6px 24px rgba(0,0,0,.25);}")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ---------- Bantuan dan miniplayer ----------
@st.dialog("Bantuan")
def bantuan():
    if ss.halaman_bantuan == "faq":
        st.button("← Kembali", on_click=atur, args=("halaman_bantuan", "menu"))
        with st.expander("Format angka apa yang bisa dimasukkan?"):
            st.write("Bulat (3, -2), desimal (0.5 atau 0,5), pecahan (1/2), akar (sqrt(2)).")
        with st.expander("Apa arti p, q, r, s, t, dan a?"):
            st.write("p dan q untuk rumus kiri px + q. r, s, t untuk rumus kanan "
                     "rx² + sx + t. a adalah titik sambung.")
        with st.expander("Kapan fungsi disebut kontinu?"):
            st.write("Saat limit kiri = limit kanan = f(a).")
        with st.expander("Apa arti bulatan di grafik?"):
            st.write("Bulatan penuh adalah nilai f(a). Bulatan kosong adalah nilai yang "
                     "didekati dari kiri tetapi tidak termasuk fungsi.")
    else:
        kiri, kanan = st.columns(2)
        kiri.button("❓ FAQ", on_click=atur, args=("halaman_bantuan", "faq"),
                    use_container_width=True)
        if kanan.button("▶️ Video", use_container_width=True):
            ss.video = True
            st.rerun()  # menutup modal


def tampilkan_miniplayer():
    with st.container(key="miniplayer"):
        kiri, kanan = st.columns(2)
        label = "Perkecil" if ss.video_besar else "Perbesar"
        kiri.button(label, on_click=atur, args=("video_besar", not ss.video_besar),
                    use_container_width=True)
        kanan.button("✕ Tutup", on_click=atur, args=("video", False),
                     use_container_width=True)
        if URL_VIDEO:
            st.video(URL_VIDEO)
        else:
            st.info("Video belum tersedia.")


# ---------- Bagian halaman ----------
def tampilkan_input():
    with st.container(key="grup_kiri"):
        st.write("**Bagian kiri:** f(x) = px + q, untuk x < a")
        for kolom, nama in zip(st.columns(2), "pq"):
            kolom.text_input(nama, key=f"in_{nama}")
    with st.container(key="grup_kanan"):
        st.write("**Bagian kanan:** f(x) = rx² + sx + t, untuk x ≥ a")
        for kolom, nama in zip(st.columns(3), "rst"):
            kolom.text_input(nama, key=f"in_{nama}")
    with st.container(key="grup_a"):
        st.text_input("Titik sambung a", key="in_a")
    st.button("Cek Kekontinuan", type="primary", on_click=cek, use_container_width=True)
    if ss.pesan_error:
        st.error(ss.pesan_error)


def tampilkan_hasil(h):
    a = fmt(h["a"])
    st.caption("Hasil untuk: " + ", ".join(f"{n} = {fmt(h[n])}" for n in "pqrsta"))

    menyala = {0: [], 1: ["fa"], 2: ["kiri"], 3: ["kanan"], 4: ["fa", "kiri", "kanan"]}
    aktif = menyala[ss.langkah] if ss.mode_cara else []
    kartu = ""
    for kunci, judul in [("fa", f"f({a})"), ("kiri", "Limit kiri"), ("kanan", "Limit kanan")]:
        kelas = "kartu menyala" if kunci in aktif else "kartu"
        kartu += f'<div class="{kelas}"><small>{judul}</small><b>{fmt(h[kunci])}</b></div>'
    st.markdown(f'<div class="kartu-baris">{kartu}</div>', unsafe_allow_html=True)

    if h["kontinu"]:
        st.success(f"**KONTINU** di x = {a}, karena limit kiri = limit kanan = f({a}).")
    else:
        st.error(f"**TIDAK KONTINU** di x = {a} (loncatan), karena limit kiri "
                 f"({fmt(h['kiri'])}) tidak sama dengan limit kanan ({fmt(h['kanan'])}).")

    nilai = [h[n] for n in "pqrsta"]
    with st.container(key="area_tabel"):
        st.write("**Nilai fungsi di sekitar titik sambung**")
        data = logika.tabel_nilai(*nilai)
        tabel = pd.DataFrame([(float(x), float(y)) for x, y in data], columns=["x", "f(x)"])
        tabel.insert(0, "Sisi", ["Kiri"] * 3 + ["Kanan"] * 3)
        sisi = {2: "Kiri", 3: "Kanan"}.get(ss.langkah) if ss.mode_cara else None
        gaya = tabel.style.format({"x": "{:.10g}", "f(x)": "{:.10g}"}).apply(
            lambda baris: ["background-color: #fde68a" if baris["Sisi"] == sisi else ""] * len(baris),
            axis=1)
        st.dataframe(gaya, hide_index=True, use_container_width=True)

    with st.container(key="area_grafik"):
        gambar = grafik.buat_grafik(*nilai)
        st.pyplot(gambar)
        plt.close(gambar)


def tampilkan_cara(h):
    p, q, r, s, t, a, kiri, kanan, fa = (
        tex(h[n]) for n in ["p", "q", "r", "s", "t", "a", "kiri", "kanan", "fa"])
    titik = fmt(h["a"])
    rumus_kanan = rf"{r} \cdot {a}^2 + {s} \cdot {a} + {t}"

    st.subheader("Cara Pengerjaan")
    st.button("📖 Konsep / Teori", on_click=pilih_langkah, args=(0,),
              type="primary" if ss.langkah == 0 else "secondary", use_container_width=True)
    for nomor, kolom in enumerate(st.columns(4), start=1):
        kolom.button(f"Langkah {nomor}", on_click=pilih_langkah, args=(nomor,),
                     type="primary" if ss.langkah == nomor else "secondary",
                     use_container_width=True)

    if ss.langkah == 0:
        st.markdown("#### Konsep kekontinuan")
        st.write("Fungsi disebut **kontinu di x = a** jika grafiknya tidak terputus di titik "
                 "itu. Syaratnya ada tiga:")
        st.markdown("1. f(a) terdefinisi\n"
                    "2. Limit f(x) saat x mendekati a ada (limit kiri = limit kanan)\n"
                    "3. Nilai limit sama dengan f(a)")
        st.latex(r"\lim_{x \to a^-} f(x) = \lim_{x \to a^+} f(x) = f(a)")
        st.write("Fungsi potongan yang diperiksa:")
        st.latex(r"f(x) = \begin{cases} px + q, & x < a \\ rx^2 + sx + t, & x \ge a \end{cases}")
        st.info("Limit adalah nilai yang **didekati** f(x) saat x makin dekat ke a. "
                "Pada bentuk ini f(a) selalu sama dengan limit kanan, jadi hasilnya hanya "
                "dua kemungkinan: kontinu atau loncatan.")
    elif ss.langkah == 1:
        st.markdown("#### 1. Hitung nilai fungsi di titik sambung")
        st.write(f"Karena x = {titik} termasuk x ≥ a, pakai rumus bagian kanan.")
        st.latex(rf"f({fmt(h['a'])}) = {rumus_kanan} = {fa}")
    elif ss.langkah == 2:
        st.markdown("#### 2. Hitung limit kiri")
        st.write("x mendekati a dari kiri (x < a), pakai rumus px + q.")
        st.latex(rf"\lim_{{x \to {fmt(h['a'])}^-}} f(x) = {p} \cdot {a} + {q} = {kiri}")
    elif ss.langkah == 3:
        st.markdown("#### 3. Hitung limit kanan")
        st.write("x mendekati a dari kanan (x > a), pakai rumus rx² + sx + t.")
        st.latex(rf"\lim_{{x \to {fmt(h['a'])}^+}} f(x) = {rumus_kanan} = {kanan}")
    else:
        st.markdown("#### 4. Tarik kesimpulan")
        st.write("Syarat kontinu: limit kiri = limit kanan = f(a).")
        if h["kontinu"]:
            st.latex(rf"{kiri} = {kanan} = {fa}")
            st.success("Ketiganya sama, jadi fungsi **kontinu**.")
        else:
            st.latex(rf"{kiri} \neq {kanan}")
            st.error("Limit kiri dan kanan berbeda, jadi fungsi **tidak kontinu** (loncatan).")
    st.caption("Angka desimal hasil akar adalah nilai pendekatan.")


def tampilkan_riwayat():
    with st.sidebar:
        st.header("Riwayat")
        if not ss.riwayat:
            st.caption("Belum ada riwayat.")
            return
        st.button("Hapus riwayat", on_click=atur, args=("riwayat", []))
        for nomor in range(len(ss.riwayat), 0, -1):  # terbaru di atas
            h = ss.riwayat[nomor - 1]
            status = "✅ Kontinu" if h["kontinu"] else "❌ Tidak kontinu"
            with st.expander(f"#{nomor} {status}"):
                st.text("\n".join(f"{n} = {h['teks'][n]}" for n in "pqrsta"))
                st.text(f"f(a)        = {fmt(h['fa'])}\n"
                        f"Limit kiri  = {fmt(h['kiri'])}\n"
                        f"Limit kanan = {fmt(h['kanan'])}")


# ---------- Susunan halaman ----------
hiasan.pasang()
pasang_css()

wadah_splash = st.empty()
if ss.splash:
    ss.nomor_splash += 1
    with wadah_splash:
        hiasan.splash(ss.splash, ss.nomor_splash)
    ss.splash = ""

if st.button("❓", key="tombol_bantuan", help="Bantuan"):
    ss.halaman_bantuan = "menu"
    bantuan()

wadah_video = st.container()
if ss.video:
    with wadah_video:
        tampilkan_miniplayer()

tampilkan_riwayat()
st.markdown('<div class="spanduk"><div class="judul">Cek Kekontinuan Fungsi</div>'
            '<div class="sub">Fungsi potongan: limit kiri, limit kanan, dan f(a)</div></div>',
            unsafe_allow_html=True)

if ss.mode_cara and ss.hasil:
    st.button("✕ Keluar dari Lihat Cara", key="keluar_atas", type="primary",
              on_click=keluar_cara)
    sisi_kiri, sisi_kanan = st.columns(2, gap="large")
    with sisi_kiri:
        with st.container(key="kartu_input"):
            tampilkan_input()
        if ss.hasil:
            with st.container(key="kartu_hasil"):
                tampilkan_hasil(ss.hasil)
    with sisi_kanan:
        if ss.hasil and ss.mode_cara:
            with st.container(key="kartu_cara"):
                tampilkan_cara(ss.hasil)
                st.button("✕ Keluar dari Lihat Cara", key="keluar_bawah",
                          on_click=keluar_cara, use_container_width=True)
else:
    with st.container(key="kartu_input"):
        tampilkan_input()
    if ss.hasil:
        with st.container(key="kartu_hasil"):
            tampilkan_hasil(ss.hasil)
        st.button("📖 Tampilkan Cara", type="primary", on_click=buka_cara,
                  use_container_width=True)

wadah_gulir = st.empty()
if ss.gulir:
    ss.nomor_gulir += 1
    with wadah_gulir:
        gulir_ke(ss.gulir, ss.nomor_gulir)
    ss.gulir = ""