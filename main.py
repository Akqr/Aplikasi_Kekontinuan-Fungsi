import streamlit as st 
import pandas as pd
import logika
import grafik
st.markdown("# Cek Kekontinuan Fungsi #")

st.write("Bagian Kiri f(x) = px + q, x < a")
col1,col2 =  st.columns(2)
with col1:
    p = st.text_input("Masukkan P")
with col2:
    q = st.text_input("Masukkan Q")
st.write("Bagian kanan  f(x) = rx² + sx + t untuk x ≥ a")
col1,col2,col3 = st.columns(3)
with col1:
    r = st.text_input("Masukkan r")
with col2:
    s = st.text_input("Masukkan s")
with col3:
    t = st.text_input("Masukkan t")
a = st.text_input("Masukkan a")
btn = st.button("Cek Kekontinuan Fungsi")
if btn:
    try:
        p = logika.ubah_ke_angka(p)
        q = logika.ubah_ke_angka(q)
        r = logika.ubah_ke_angka(r)
        s = logika.ubah_ke_angka(s)
        t = logika.ubah_ke_angka(t)
        a = logika.ubah_ke_angka(a)
    except(ValueError,ZeroDivisionError):
        st.error("Input tidak valid. Contoh Input yang valid: 3, 0.5, 1/2, sqrt(2)")
        st.stop()
    limit_kiri = logika.limit_kiri(p = p,q = q,a = a)
    limit_kanan = logika.limit_kanan(r,s,t,a)
    kontinu = logika.kontinu(limit_kiri,limit_kanan,limit_kanan)
    if kontinu:
        st.success("KONTINU")
        
    else:
        st.error("TIDAK KONTINU")
    tabel = pd.DataFrame(logika.tabel_nilai(p,q,r,s,t,a),columns=["x","f(x)"])
    st.dataframe(tabel,hide_index=True)
    st.pyplot(grafik.buat_grafik(p,q,r,s,t,a))