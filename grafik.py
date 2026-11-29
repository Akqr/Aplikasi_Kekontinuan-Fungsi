import math

import matplotlib.pyplot as plt
import numpy as np

# palet warna, sama dengan tampilan aplikasi
TINTA = "#1F3A5F"
BIRU_ABU = "#6B7F99"
EMAS = "#C8861A"
KERTAS = "#FFFDF8"
KISI = "#D9D6CB"


def buat_grafik(p, q, r, s, t, a, sorot=None):
    """Gambar fungsi potongan. sorot: None, "fa", atau "semua"."""
    a, p, q, r, s, t = (float(n) for n in (a, p, q, r, s, t))

    x_kiri = np.linspace(a - 3, a, 100)
    y_kiri = p * x_kiri + q
    x_kanan = np.linspace(a, a + 3, 100)
    y_kanan = r * (x_kanan ** 2) + s * x_kanan + t
    kiri = p * a + q
    kanan = r * (a ** 2) + s * a + t
    sama = math.isclose(kiri, kanan, abs_tol=1e-9)

    fig, ax = plt.subplots(figsize=(7, 3.6), layout="constrained")
    fig.patch.set_facecolor(KERTAS)
    ax.set_facecolor(KERTAS)

    # kisi besar dan kecil
    ax.minorticks_on()
    ax.grid(which="major", color=KISI, linewidth=0.9)
    ax.grid(which="minor", color=KISI, linewidth=0.4, alpha=0.5)
    ax.set_axisbelow(True)
    for garis in ax.spines.values():
        garis.set_color(KISI)
    ax.tick_params(which="both", colors=BIRU_ABU, labelsize=8)

    tebal = 3.2 if sorot == "semua" else 2.2
    ax.plot(x_kiri, y_kiri, color=BIRU_ABU, linewidth=tebal, label="Kiri: px + q (x < a)")
    ax.plot(x_kanan, y_kanan, color=TINTA, linewidth=tebal, label="Kanan: rx² + sx + t (x ≥ a)")
    ax.axvline(a, color=EMAS, linestyle="--", linewidth=1, label=f"x = a = {a:.4g}")

    # lingkaran cahaya untuk bagian yang disorot
    if sorot:
        ax.scatter(a, kanan, s=420, color=EMAS, alpha=0.3, zorder=3)
        if sorot == "semua" and not sama:
            ax.scatter(a, kiri, s=420, color=EMAS, alpha=0.3, zorder=3)

    # bulatan penuh: f(a)
    ax.scatter(a, kanan, s=60, color=EMAS, edgecolors=TINTA, zorder=4)
    label = {"textcoords": "offset points", "fontsize": 9, "color": TINTA,
             "bbox": {"boxstyle": "round", "fc": KERTAS, "ec": KISI}}
    geser_kanan = 12 if sama or kanan >= kiri else -18
    ax.annotate(f"f(a): ({a:.4g}, {kanan:.4g})", (a, kanan), xytext=(10, geser_kanan), **label)

    # bulatan kosong: limit kiri yang tidak tercapai (loncatan)
    if not sama:
        ax.scatter(a, kiri, s=60, facecolors=KERTAS, edgecolors=TINTA, linewidths=1.6, zorder=4)
        geser_kiri = 12 if kiri > kanan else -18
        ax.annotate(f"({a:.4g}, {kiri:.4g})", (a, kiri), xytext=(10, geser_kiri), **label)

    ax.margins(y=0.18)  # ruang agar label titik tidak keluar bingkai
    ax.set_xlabel("x", color=TINTA)
    ax.set_ylabel("f(x)", color=TINTA)
    ax.legend(loc="best", fontsize=8, facecolor=KERTAS, edgecolor=KISI, labelcolor=TINTA)
    return fig


if __name__ == "__main__":
    buat_grafik(1, 0, 1, 0, 2, 1)  # p, q, r, s, t, a
    plt.show()