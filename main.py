from fractions import Fraction

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import grafik
import hiasan
import logika

URL_VIDEO = ""  # isi dengan link YouTube atau nama file video
BATAS = 1_000_000  # angka lebih besar dari ini ditolak

st.set_page_config(
    page_title="Cek Kekontinuan Fungsi",
    page_icon="📈",
    layout="wide",
)

# ---------- Nilai awal (hilang kalau halaman di-refresh) ----------
awal = {"in_p": "1", "in_q": "1", "in_r": "1", "in_s": "0", "in_t": "-1", "in_a": "2",
        "hasil": None, "pesan_error": "", "riwayat": [], "mode_cara": False,
        "langkah": 1, "halaman_bantuan": "menu", "video": False, "video_besar": False,
        "splash": "Cek Kekontinuan Fungsi", "nomor_splash": 0}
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


def tex(x, kurung=True):
    """Angka menjadi LaTeX. Angka negatif diberi kurung bila diminta."""
    if isinstance(x, Fraction) and x.denominator != 1:
        tanda = "-" if x < 0 else ""
        teks = rf"{tanda}\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"
    else:
        teks = fmt(x)
    return rf"\left({teks}\right)" if kurung and x < 0 else teks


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


def bersihkan():
    """Kosongkan semua kotak dan hasil. Riwayat tetap disimpan."""
    for nama in "pqrsta":
        ss[f"in_{nama}"] = ""
    ss.hasil = None
    ss.pesan_error = ""
    ss.mode_cara = False
    ss.langkah = 1


def atur(kunci, nilai):
    ss[kunci] = nilai


def buka_cara():
    ss.mode_cara = True
    ss.langkah = 0  # mulai dari konsep
    ss.splash = "Lihat Cara"


def keluar_cara():
    ss.mode_cara = False
    ss.splash = "Kembali"


# ---------- Tampilan (CSS) ----------
def pasang_css():
    # kotak input yang menyala untuk tiap langkah
    sorotan = {0: [], 1: ["r", "s", "t", "a"], 2: ["p", "q", "a"],
               3: ["r", "s", "t", "a"], 4: []}
    css = """
    .kartu-baris {display:flex; gap:10px; flex-wrap:wrap; margin-bottom:10px;}
    .kartu {flex:1; min-width:110px; padding:8px; border:1px solid #D9D6CB;
            border-radius:12px; text-align:center;}
    .kartu small {display:block; opacity:.7;}
    .kartu b {font-size:1.35rem; overflow-wrap:anywhere;}
    .menyala {border-color:#C8861A !important; background:#FBF0D6 !important;
              animation:nyala 1.4s ease-in-out infinite;}
    @keyframes nyala {0%,100% {box-shadow:0 0 3px #C8861A;}
                      50% {box-shadow:0 0 14px #C8861A;}}
    .st-key-tombol_bantuan {position:fixed; right:24px; bottom:24px; z-index:1001;
                            width:auto !important;}
    .st-key-tombol_bantuan button {width:56px; height:56px; border-radius:50%;
                            box-shadow:0 4px 12px rgba(0,0,0,.25);}
    """
    if ss.mode_cara and ss.hasil:
        pilih = [f".st-key-kotak_{n}" for n in sorotan[ss.langkah]]
        if ss.langkah == 4:
            pilih.append(".st-key-kartu_grafik")
        if pilih:
            css += (f"{', '.join(pilih)} {{background:#FBF0D6; border-radius:10px; "
                    "animation:nyala 1.4s ease-in-out infinite;}")
    lebar = "min(640px, 90vw)" if ss.video_besar else "min(320px, 80vw)"
    css += (".st-key-miniplayer {position:fixed; right:24px; bottom:96px; z-index:1000; "
            f"width:{lebar} !important; background:#FFFDF8; padding:10px; border-radius:12px; "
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
def kotak_input(kolom, nama):
    with kolom:
        with st.container(key=f"kotak_{nama}"):
            st.text_input(nama, key=f"in_{nama}")


def tampilkan_input(ringkas=False):
    if ringkas:  # mode cara: enam kotak dalam satu baris
        for kolom, nama in zip(st.columns(6), "pqrsta"):
            kotak_input(kolom, nama)
    else:
        st.write("**Bagian kiri**")
        st.latex(r"\Large f(x) = px + q, \quad x < a")
        for kolom, nama in zip(st.columns(2), "pq"):
            kotak_input(kolom, nama)
        st.write("**Bagian kanan**")
        st.latex(r"\Large f(x) = rx^2 + sx + t, \quad x \ge a")
        for kolom, nama in zip(st.columns(3), "rst"):
            kotak_input(kolom, nama)
        st.write("**Titik sambung**")
        kotak_input(st.container(), "a")
    tombol_cek, tombol_bersih = st.columns([2, 1])
    tombol_cek.button("Cek Kekontinuan", type="primary", on_click=cek, use_container_width=True)
    tombol_bersih.button("🧹 Bersihkan", on_click=bersihkan, use_container_width=True)
    if ss.pesan_error:
        st.error(ss.pesan_error)


def status(kontinu, pesan):
    kelas = "ya" if kontinu else "tidak"
    st.markdown(f'<div class="status {kelas}">{pesan}</div>', unsafe_allow_html=True)


def tampilkan_kartu(h):
    a = fmt(h["a"])
    menyala = {0: [], 1: ["fa"], 2: ["kiri"], 3: ["kanan"], 4: ["fa", "kiri", "kanan"]}
    aktif = menyala[ss.langkah] if ss.mode_cara else []
    kartu = ""
    for kunci, judul in [("fa", f"f({a})"), ("kiri", "Limit kiri"), ("kanan", "Limit kanan")]:
        kelas = "kartu menyala" if kunci in aktif else "kartu"
        kartu += f'<div class="{kelas}"><small>{judul}</small><b>{fmt(h[kunci])}</b></div>'
    st.markdown(f'<div class="kartu-baris">{kartu}</div>', unsafe_allow_html=True)


def tampilkan_kesimpulan(h):
    a = fmt(h["a"])
    st.caption("Hasil untuk: " + ", ".join(f"{n} = {fmt(h[n])}" for n in "pqrsta"))
    if h["kontinu"]:
        status(True, f"<b>KONTINU</b> di x = {a}, karena limit kiri = limit kanan = f({a}).")
    else:
        status(False, f"<b>TIDAK KONTINU</b> di x = {a} (loncatan), karena limit kiri "
                      f"({fmt(h['kiri'])}) tidak sama dengan limit kanan ({fmt(h['kanan'])}).")


def tampilkan_tabel(h):
    with st.container(key="kartu_tabel"):
        st.write("**Nilai fungsi di sekitar titik sambung**")
        data = logika.tabel_nilai(*[h[n] for n in "pqrsta"])
        tabel = pd.DataFrame([(float(x), float(y)) for x, y in data], columns=["x", "f(x)"])
        tabel.insert(0, "Sisi", ["Kiri"] * 3 + ["Kanan"] * 3)
        sisi = {2: "Kiri", 3: "Kanan"}.get(ss.langkah) if ss.mode_cara else None
        gaya = tabel.style.format({"x": "{:.10g}", "f(x)": "{:.10g}"}).apply(
            lambda baris: ["background-color: #F6E3B4" if baris["Sisi"] == sisi else ""] * len(baris),
            axis=1)
        st.dataframe(gaya, hide_index=True, use_container_width=True)


def tampilkan_grafik(h):
    sorot = {1: "fa", 4: "semua"}.get(ss.langkah) if ss.mode_cara else None
    with st.container(key="kartu_grafik"):
        gambar = grafik.buat_grafik(*[h[n] for n in "pqrsta"], sorot=sorot)
        st.pyplot(gambar)
        plt.close(gambar)


def tampilkan_cara(h):
    p, q, r, s, t, a = (tex(h[n]) for n in "pqrsta")
    # hasil akhir ditulis tanpa kurung
    kiri, kanan, fa = (tex(h[n], kurung=False) for n in ["kiri", "kanan", "fa"])
    titik = fmt(h["a"])
    x = tex(h["a"], kurung=False)
    rumus_kanan = rf"{r} \cdot {a}^2 + {s} \cdot {a} + {t}"

    st.subheader("Cara Pengerjaan")
    st.button("📖 Konsep / Teori", on_click=atur, args=("langkah", 0),
              type="primary" if ss.langkah == 0 else "secondary", use_container_width=True)
    for nomor, kolom in enumerate(st.columns(4), start=1):
        kolom.button(f"Langkah {nomor}", on_click=atur, args=("langkah", nomor),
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
        st.caption("Limit adalah nilai yang **didekati** f(x) saat x makin dekat ke a. "
                "Pada bentuk ini f(a) selalu sama dengan limit kanan, jadi hasilnya hanya "
                "dua kemungkinan: kontinu atau loncatan.")
    elif ss.langkah == 1:
        st.markdown("#### 1. Hitung nilai fungsi di titik sambung")
        st.write("Karena x = a termasuk x ≥ a, pakai rumus bagian kanan.")
        st.write("**Rumus:**")
        st.latex(r"f(a) = ra^2 + sa + t")
        st.write("**Masukkan angkanya:**")
        st.latex(rf"f({x}) = {rumus_kanan} = {fa} \qquad \text{{(i)}}")
    elif ss.langkah == 2:
        st.markdown("#### 2. Hitung limit kiri")
        st.write("x mendekati a dari kiri (x < a), pakai rumus bagian kiri.")
        st.write("**Rumus:**")
        st.latex(r"\lim_{x \to a^-} f(x) = \lim_{x \to a^-} (px + q) = pa + q")
        st.write("**Masukkan angkanya:**")
        st.latex(rf"""\begin{{aligned}}
            \lim_{{x \to {x}^-}} f(x) &= \lim_{{x \to {x}^-}} \left({p}x + {q}\right) \\
            &= {p} \cdot {a} + {q} \\
            &= {kiri}
            \end{{aligned}} \qquad \text{{(ii)}}""")
    elif ss.langkah == 3:
        st.markdown("#### 3. Hitung limit kanan")
        st.write("x mendekati a dari kanan (x > a), pakai rumus bagian kanan.")
        st.write("**Rumus:**")
        st.latex(r"\lim_{x \to a^+} f(x) = \lim_{x \to a^+} (rx^2 + sx + t) = ra^2 + sa + t")
        st.write("**Masukkan angkanya:**")
        st.latex(rf"""\begin{{aligned}}
            \lim_{{x \to {x}^+}} f(x) &= \lim_{{x \to {x}^+}} \left({r}x^2 + {s}x + {t}\right) \\
            &= {rumus_kanan} \\
            &= {kanan}
            \end{{aligned}} \qquad \text{{(iii)}}""")
    else:
        st.markdown("#### 4. Tarik kesimpulan")
        st.write("Bandingkan hasil dari tiga langkah sebelumnya:")
        st.latex(rf"""\begin{{aligned}}
            \text{{(i)}} \quad & f({x}) = {fa} \\
            \text{{(ii)}} \quad & \lim_{{x \to {x}^-}} f(x) = {kiri} \\
            \text{{(iii)}} \quad & \lim_{{x \to {x}^+}} f(x) = {kanan}
            \end{{aligned}}""")
        if h["kontinu"]:
            st.latex(r"\text{(i)} = \text{(ii)} = \text{(iii)}")
            status(True, f"Karena <b>(i) = (ii) = (iii)</b>, yaitu nilai fungsi, limit kiri, "
                         f"dan limit kanan sama, maka f(x) <b>kontinu</b> di x = {titik}.")
        else:
            st.latex(r"\text{(ii)} \neq \text{(iii)}")
            status(False, f"Karena <b>(ii) ≠ (iii)</b>, limit di x = {titik} tidak ada. "
                          f"Walaupun f({titik}) terdefinisi, f(x) <b>tidak kontinu</b> "
                          f"di x = {titik} (loncatan).")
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
st.markdown('<div class="judul-halaman">Cek Kekontinuan Fungsi</div>', unsafe_allow_html=True)

if ss.mode_cara and ss.hasil:
    sisi_kiri, sisi_kanan = st.columns(2, gap="medium")
    with sisi_kiri:
        with st.container(key="kartu_input"):
            tampilkan_input(ringkas=True)
    if ss.mode_cara and ss.hasil:  # input salah akan menutup mode cara
        with sisi_kiri:
            tampilkan_kartu(ss.hasil)
            if ss.langkah in (2, 3):
                tampilkan_tabel(ss.hasil)
            else:
                tampilkan_grafik(ss.hasil)
        with sisi_kanan:
            with st.container(key="kartu_cara"):
                st.button("✕ Keluar dari Lihat Cara", key="keluar", on_click=keluar_cara,
                          use_container_width=True)
                tampilkan_cara(ss.hasil)
else:
    atas_kiri, atas_kanan = st.columns(2, gap="medium")
    with atas_kiri:
        with st.container(key="kartu_input"):
            tampilkan_input()
    with atas_kanan:
        with st.container(key="kartu_hasil"):
            st.subheader("Hasil")
            if ss.hasil:
                tampilkan_kartu(ss.hasil)
                tampilkan_kesimpulan(ss.hasil)
                st.button("📖 Tampilkan Cara", type="primary", on_click=buka_cara,
                          use_container_width=True)
            else:
                st.caption("Isi angkanya, lalu tekan Cek Kekontinuan.")
    if ss.hasil:
        bawah_kiri, bawah_kanan = st.columns([3, 2], gap="medium")
        with bawah_kiri:
            tampilkan_grafik(ss.hasil)
        with bawah_kanan:
            tampilkan_tabel(ss.hasil)