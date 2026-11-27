import matplotlib.pyplot as plt
import numpy as np
import math

def buat_grafik(p,q,r,s,t,a):
    a = float(a)
    p = float(p)
    q = float(q)
    r = float(r)
    s = float(s)
    t = float(t)
    x_kiri = np.linspace(a - 3,a,100)
    y_kiri = p * x_kiri + q
    x_kanan = np.linspace(a + 3,a,100)
    y_kanan = r * (x_kanan**2) + s * x_kanan + t
    fig,ax = plt.subplots()
    ax.plot(x_kiri,y_kiri)
    ax.plot(x_kanan,y_kanan)
    kiri = p * a + q
    kanan = r * (a**2) + s * a + t
    ax.scatter(a,kanan,color="orange",zorder=3)
    if not math.isclose(kiri,kanan,abs_tol=1e-9):
        ax.scatter(a,kiri,edgecolors="blue",zorder=3,facecolors="white")
    return fig
buat_grafik(1,1,1,0,-1,2)
plt.show()