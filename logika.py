import math
from fractions import Fraction
def ubah_ke_angka(teks):
    teks = teks.strip().replace(",",".")
    if teks.startswith("sqrt(") and teks.endswith(")"):
        isi = teks[5:-1]
        return math.sqrt(Fraction(isi))
    return Fraction(teks)
def limit_kiri(p,q,a):
    hasil = p * a + q
    
    return hasil
def limit_kanan(r, s,t,a):
    hasil = r * (a**2) + s * a + t
    return hasil
def kontinu(kiri,kanan,fa):
    if math.isclose(kiri,kanan,abs_tol=1e-9) and math.isclose(kiri,fa,abs_tol=1e-9):
        return True
    else:
        return False
def tabel_nilai(p,q,r,s,t,a):
    tabel = []
    for jarak in [0.1,0.01,0.001]:
        x = a - jarak
        y = limit_kiri(p,q,x)
        tabel.append((x,y))
    for jarak in [0.1,0.01,0.001]:
        x = a + jarak
        y = limit_kanan(r,s,t,a=x)
        tabel.append((x,y))
    return tabel


