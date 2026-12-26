import streamlit as st

from tampilan import NAMA_APP, foto_mobil

ANGGOTA = [  # nama, panggilan, akun GitHub
    ("Zacky Bayu Prasongko", "Zacky", "Kingarthuria"),
    ("Irfan Agung Nugroho", "Irfan", "Irpaannn"),
    ("Muhamad Rafa Marzalino", "Rafa", "rafamarzalinoo"),
    ("Rizqi Ramadhan", "Rizqi", "bohlamisasi"),
    ("Bryan Erga Satria", "Bryan", "BryanErga"),
    ("Ajeng Dwi Shafira", "Ajeng", "ajengdwsh"),
    ("Rangga Khairy", "Rangga", "ranggakhairy"),
]


def kartu_anggota(nama, panggilan, akun):
    """Nama panggilan ditulis di plat depan mobil: di Inggris plat bisa dipesan dengan tulisan pribadi."""
    return (f'<div class="anggota"><div class="plat"><span>UK</span><strong>{panggilan}</strong></div><h2>{nama}</h2>'
            f'<a href="https://github.com/{akun}" target="_blank" rel="noopener">@{akun}</a></div>')


st.html(f'<div class="spanduk"><div><h1>Tentang pembuat</h1><p>Tujuh mahasiswa yang membuat {NAMA_APP} '
        f'untuk tugas Data Mining, semester 5.</p></div>{foto_mobil("ford_mustang", "masuk")}</div>')
st.html('<div class="tim">' + "".join(kartu_anggota(*orang) for orang in ANGGOTA) + "</div>")
