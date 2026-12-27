from urllib.parse import quote

import streamlit as st

from taksiran import (LEBAR_BIASA, LEBAR_SULIT, MIN_IKLAN, PELUANG_BIASA, PELUANG_SULIT, angka_lazim, muat_lazim, muat_model,
                      pound, rentang_tahun, taksir)
from tampilan import FOTO, NAMA_APP, PEMBUAT_LAIN, foto_mobil

# Angka disalin dari notebook sederhana: uji silang 5-fold di bagian 6, data uji di bagian 7
MODEL = [("HistGradientBoosting (dipakai)", 6.60), ("Random Forest", 7.17), ("KNN", 8.30),
         ("Decision Tree", 8.49), ("Regresi linear", 9.77), ("Median per tipe dan tahun", 13.47),
         ("Median per tipe", 28.15), ("Median seluruh data", 47.39)]


# Temuan disalin dari notebook sederhana. Pengaruh tiap ciri: SHAP pada 100 mobil uji (bagian 7.4).
# Harga tengah: data latih, sama dengan bagian 4.1 dan 4.2 (tahun sebelum 2007 digabung karena iklannya sedikit)
PENGARUH = [("Tipe mobil", 3800), ("Tahun", 2303), ("Jarak tempuh", 1290), ("Ukuran mesin", 1041)]
# Satu mobil contoh, Audi A5 2018: notebook sederhana bagian 7.4, mobil pertama dari 100 mobil uji (tidak
# dipilih-pilih). "Lainnya" = bahan bakar, pajak, dan merek. Jumlah angka bulat bisa selisih £1 dari taksiran
RINCIAN_AWAL, RINCIAN_AKHIR, RINCIAN_IKLAN = 12769, 32443, 28471
RINCIAN_LANGKAH = [("Tipe A5", 9094), ("Irit BBM 36,7 mpg", 3714), ("Mesin 3,0", 3323), ("Tahun 2018", 3217),
                   ("Semi-otomatis", 771), ("Jarak 29.683 mil", -737), ("Lainnya", 291)]
PER_TAHUN = [("2006 ke bawah", 2691), ("2007", 2995), ("2008", 3372), ("2009", 3750), ("2010", 4299),
             ("2011", 5495), ("2012", 6990), ("2013", 7799), ("2014", 8995), ("2015", 10400), ("2016", 11999),
             ("2017", 12900), ("2018", 14200), ("2019", 21990), ("2020", 26990)]
PER_JARAK = [("Sampai 1 ribu mil", 24445), ("1–10 ribu mil", 20980), ("10–40 ribu mil", 13100),
             ("40–80 ribu mil", 10498), ("Di atas 80 ribu mil", 7393)]
PER_TRANSMISI = [("Semi-otomatis", 22235), ("Otomatis", 19200), ("Manual", 11000)]


def grafik_temuan(baris, rapat=False):
    paling_besar = max(nilai for _, nilai in baris)
    kelas = "batang temuan rapat" if rapat else "batang temuan"
    # Batang terpanjang hitam, sama seperti model terbaik di "Data dan model"
    return "".join(f'<div class="{kelas}{" terpilih" if nilai == paling_besar else ""}"><span>{nama}</span>'
                   f'<div><i style="width:{nilai / paling_besar * 100:.1f}%"></i></div>'
                   f'<b>{pound(nilai)}</b></div>' for nama, nilai in baris)


def grafik_rincian():
    """Waterfall: mulai dari rata-rata, tiap hal menaikkan atau menurunkan, sampai taksiran."""
    titik = [RINCIAN_AWAL]
    for _, ubah in RINCIAN_LANGKAH:
        titik.append(titik[-1] + ubah)
    # Sumbu tidak mulai dari nol supaya naik turunnya terbaca, jadi awal dan akhir berupa garis, bukan batang
    kiri = min(titik) - 1000
    lebar = max(titik) + 250 - kiri

    def letak(nilai):
        return (nilai - kiri) / lebar * 100

    def baris(nama, isi, angka, kelas=""):
        return f'<div class="tangga{kelas}"><span>{nama}</span><div>{isi}</div><b>{angka}</b></div>'

    def garis(nilai):
        return f'<i class="titik" style="left:{letak(nilai):.1f}%"></i>'

    html = baris("Rata-rata taksiran", garis(RINCIAN_AWAL), pound(RINCIAN_AWAL))
    for (nama, ubah), dari, ke in zip(RINCIAN_LANGKAH, titik, titik[1:]):
        arah, tanda = ("naik", "+") if ubah > 0 else ("turun", "−")
        batang = f'<i class="{arah}" style="left:{letak(min(dari, ke)):.1f}%;width:{abs(ubah) / lebar * 100:.1f}%"></i>'
        html += baris(nama, batang, tanda + pound(abs(ubah)))
    html += baris("<strong>Taksiran</strong>", garis(RINCIAN_AKHIR), pound(RINCIAN_AKHIR), " akhir")
    return html + ('<p class="kunci"><span><i class="naik"></i>menaikkan</span><span><i class="turun"></i>menurunkan</span>'
                   f'<span class="iklan">Harga di iklan: {pound(RINCIAN_IKLAN)}</span></p>')


def kartu_temuan(kunci, judul, baris, arti="", rapat=False):
    with st.container(key=f"kartu_temuan_{kunci}", border=True):
        st.subheader(judul, anchor=False)
        if arti:
            st.markdown(arti)
        st.html(grafik_temuan(baris, rapat))


# Mobil contoh untuk menjelaskan kartu harga; versi tuanya memunculkan kotak merah
CONTOH_MOBIL = dict(brand="volkswagen", model="Golf", year=2019, mileage=20000, transmission="Manual",
                    fuelType="Petrol", engineSize=2.0)  # mpg dan pajak: angka lazim, sama seperti contoh di formulir
TAHUN_TUA = 2009
TIPE_BARU = ("skoda", "Kamiq")  # contoh tahun yang belum ada di data: tipe yang iklannya baru mulai belakangan


@st.cache_resource
def cara_baca():
    """Isi kartu harga dijelaskan urut dari atas. Tiap butir satu kotak: potongan kartunya, lalu artinya."""
    model = muat_model()
    lazim = muat_lazim()

    def taksir_contoh(mobil):
        mpg, pajak = angka_lazim(lazim, mobil)
        return taksir(model, {**mobil, "mpg": mpg, "tax": pajak})

    harga, rendah, tinggi, _ = taksir_contoh(CONTOH_MOBIL)
    harga_tua, rendah_tua, tinggi_tua, _ = taksir_contoh({**CONTOH_MOBIL, "year": TAHUN_TUA})
    tahun_kosong = rentang_tahun(lazim)[TIPE_BARU][0] - 7  # jauh sebelum iklan tertuanya

    def potongan(label, nilai, kelas=""):
        return f'<div class="contoh{kelas}"><span>{label}</span><strong>{nilai}</strong></div>'

    def merah(pesan):
        return f'<div class="contoh awas"><strong>{pesan}</strong></div>'

    # Tiap kelompok: judul, pengantar (boleh kosong), lalu pasangan (potongan kartu, artinya)
    kelompok = [
        ("Harga", "", [
            (potongan("Taksiran harga iklan", pound(harga), " besar"),
             "Kira-kira segini mobil seperti itu dipasang di iklan jual pada tahun 2020."),
            (potongan("Kisaran acuan", f"{pound(rendah)} sampai {pound(tinggi)}"),
             f"Harga di iklan jarang persis sama dengan perkiraan. Karena itu kami beri jarak {LEBAR_BIASA:.0%} ke "
             f"bawah dan ke atas. Saat kami coba, harga {PELUANG_BIASA} mobil berada di kisaran ini."),
        ]),
        ("Kotak merah",
         f"Muncul kalau perkiraannya kurang pasti. Isianmu belum tentu salah. Kisarannya kami lebarkan jadi "
         f"{LEBAR_SULIT:.0%}, dan kalimat “{PELUANG_BIASA}” tidak ditulis. Yang muncul selalu hanya satu.", [
            (merah("Mobil tua atau murah lebih sulit ditaksir."),
             f"Mobilnya buatan 2010 atau lebih lama, atau perkiraannya di bawah £5.000. Kisaran {LEBAR_SULIT:.0%} pun "
             f"hanya pas untuk {PELUANG_SULIT} mobil. Kalau Golf tadi buatan {TAHUN_TUA}, perkiraannya "
             f"{pound(harga_tua)}, kisarannya {pound(rendah_tua)} sampai {pound(tinggi_tua)}."),
            (merah(f"Belum ada iklan Skoda Kamiq tahun\u00a0{tahun_kosong} di data kami."),
             "Tahunnya lebih lama atau lebih baru daripada semua iklan tipe itu."),
            (merah("Belum ada iklan Volkswagen Golf 6,6\u00a0L bensin di data kami."),
             "Tipe, mesin, dan bahan bakarnya tidak pernah muncul bersama di data kami."),
            (merah("Iklan BMW i8 hanya sedikit di data kami."),
             f"Iklan tipe itu kurang dari {MIN_IKLAN} di data yang dipakai melatih model."),
        ]),
        ("Data yang dipakai", "", [
            (potongan("Tahun", CONTOH_MOBIL["year"]),
             "Ini isianmu, jadi periksa sekali lagi. Kalau ada yang salah, tekan tombol Ubah di atas kartu, "
             "lalu taksir ulang."),
        ]),
    ]
    html = '<div class="baca"><p>Contohnya VW Golf 2019, mesin 2,0 liter, sudah dipakai 20.000 mil.</p>'
    for judul, pengantar, butir in kelompok:
        html += f"<h4>{judul}</h4>" + (f"<p>{pengantar}</p>" if pengantar else "")
        html += "".join(f'<div class="butir">{contoh}<p>{arti}</p></div>' for contoh, arti in butir)
    return html + "</div>"


@st.cache_resource
def cakupan():
    """Merek, tipe, dan tahun yang dikenal model, dibaca dari berkasnya supaya tidak diketik tangan."""
    model = muat_model()
    tipe = model["models_per_brand"]
    awal, akhir = model["ranges"]["year"]
    return len(tipe), sum(map(len, tipe.values())), int(awal), int(akhir)


def batasan():
    merek, tipe, awal, akhir = cakupan()
    butir = [
        ("Harga iklan di Inggris sekitar 2020",
         "Yang ditaksir harga yang dipasang penjual, dalam pound. Harga setelah ditawar, harga sekarang, "
         "dan harga di Indonesia bisa jauh berbeda. Angka ini juga bukan jaminan mobil laku."),
        ("Hanya mobil yang ada di daftar",
         f"{merek} merek dan {tipe} tipe, buatan {awal} sampai {akhir}. Kalau tipe mobilmu tidak ada, "
         f"{NAMA_APP} belum bisa menaksirnya. Jangan memilih tipe lain yang mirip."),
        ("Kondisi mobil tidak dinilai",
         "Bekas tabrakan, riwayat servis, jumlah pemilik, warna, fitur tambahan, dan lokasi penjual "
         "tidak ikut dihitung."),
        # Notebook sederhana bagian 2.6, 3.2, dan 7.6: tidak ada baris yang jelas-jelas listrik murni
        ("Mobil listrik murni belum bisa ditaksir",
         "Di data kami tidak ada mobil yang jelas-jelas listrik murni, jadi tidak ada pilihan “Listrik” di formulir."),
        # Tipe jarang: notebook sederhana bagian 7.5
        ("Mobil yang jarang ada di data kurang bisa diandalkan",
         "Tipe yang jarang diiklankan lebih sering meleset."),
    ]
    return '<div class="batasan">' + "".join(f"<div><strong>{judul}</strong><p>{isi}</p></div>"
                                             for judul, isi in butir) + "</div>"

st.html(f'<div class="spanduk"><div><h1>Tentang {NAMA_APP}</h1><p>{NAMA_APP} (dari kata "taksir") menaksir harga iklan '
        'mobil bekas di Inggris dari spesifikasinya. Pada 19.488 iklan yang tidak dipakai melatih model, '
        f'taksirannya rata-rata meleset 6,42%.</p></div>{foto_mobil("volkswagen_golf", "masuk")}</div>')

# Bagian teknis dipisah, supaya yang bukan orang data tidak harus melewatinya
pengguna, teknis, temuan = st.tabs(["Panduan", "Data dan model", "Temuan"])

with pengguna:
    kiri, kanan = st.columns(2, gap="medium")
    with kiri:
        with st.container(key="kartu_masalah", border=True, height="stretch"):
            st.subheader("Masalah yang dibantu", anchor=False)
            st.markdown("Penjual dan pembeli mobil bekas perlu patokan harga yang cepat. Menurut penalaran kami "
                        "(bukan temuan dari data), tanpa patokan itu penjual bisa memasang harga terlalu rendah atau "
                        "terlalu tinggi, dan pembeli bisa membayar lebih mahal dari harga pasaran.")
    with kanan:
        with st.container(key="kartu_siapa", border=True, height="stretch"):
            st.subheader("Untuk siapa", anchor=False)
            st.markdown(f"""
Menurut perkiraan kami, {NAMA_APP} berguna untuk:

- **Penjual** yang mau memasang iklan dan mencari patokan harga.
- **Pembeli** yang mau mengecek apakah harga sebuah iklan wajar.
""")
    # Selebar halaman: cara membaca butuh tempat untuk contoh dan penjelasan bersebelahan
    with st.container(key="kartu_baca", border=True):
        st.subheader("Cara membaca hasil", anchor=False)
        st.html(cara_baca())
    with st.container(key="kartu_batas", border=True):
        st.subheader("Batasan", anchor=False)
        st.html(batasan())

with teknis:
    st.write("Tugas data mining jenis estimasi, bukan peramalan: satu iklan dinilai sendiri, tanpa urutan waktu.")
    a, b, c = st.columns(3)
    a.metric("Iklan yang dipakai", "97.436", border=True)
    b.metric("Merek mobil", "9", border=True)
    c.metric("Rata-rata meleset", "6,42%", border=True, help="MAPE pada data uji. MAE £1.035")

    kiri, kanan = st.columns([3, 2], gap="medium")
    with kiri:
        with st.container(key="kartu_model", border=True):
            st.subheader("Model yang kami bandingkan", anchor=False)
            st.markdown("Rata-rata meleset pada lima kali percobaan di data latih. Makin pendek, makin baik. "
                        "Tiga baris terbawah adalah tebakan sederhana tanpa model, sebagai pembanding.")
            paling_besar = max(nilai for _, nilai in MODEL)
            st.html("".join(
                f'<div class="batang{" terpilih" if i == 0 else ""}"><span>{nama}</span>'
                f'<div><i style="width:{nilai / paling_besar * 100:.1f}%"></i></div>'
                f'<b>{f"{nilai:.2f}".replace(".", ",")}%</b></div>'
                for i, (nama, nilai) in enumerate(MODEL)))
            st.markdown("Pada data yang disisihkan untuk ujian akhir, model terpilih meleset **6,42%**, sedangkan "
                        "tebakan sederhana terbaik meleset **12,64%**.")
        with st.container(key="kartu_akurasi", border=True):
            st.subheader("Akurasi pada data uji", anchor=False)
            st.write("Diukur pada 19.488 iklan yang tidak dipakai melatih model.")
            st.markdown("**Meleset** artinya selisih antara taksiran dan harga di iklan. Contoh: harga iklan "
                        "£20.000, taksirannya £21.000, berarti meleset £1.000 atau 5%.")
            # Angka dari notebook sederhana bagian 7 dan 9. Baris "10% atau kurang" dihitung dari semua mobil uji,
            # berbeda dari "8 dari 10" di kartu harga (kisaran acuan, design/cek_rentang.py)
            st.table({"Yang diukur": ["Rata-rata meleset", "Rata-rata meleset dalam pound",
                                      "Setengah dari semua mobil melesetnya di bawah",
                                      "Mobil yang melesetnya 10% atau kurang", "Mobil 2010 ke bawah, rata-rata meleset",
                                      "Taksiran di bawah £5.000, rata-rata meleset"],
                      "Hasil": ["6,42%", "£1.035", "4,92% (sekitar £684)", "80,6% dari semua mobil", "24,16%", "19,79%"]})
    with kanan:
        with st.container(key="kartu_alur", border=True):
            st.subheader("Cara kami mengerjakan", anchor=False)
            st.markdown("""
1. **Memahami masalah**: menaksir harga iklan yang wajar.
2. **Memahami data**: 99.187 iklan dari sembilan berkas merek.
3. **Menyiapkan data**: buang salinan dan baris tak wajar, bagi data latih dan uji.
4. **Membuat model**: delapan cara menaksir dibandingkan.
5. **Menilai**: dicek pada data uji.
6. **Memakai**: model disimpan dan dipakai aplikasi ini.
""")
        with st.container(key="kartu_data", border=True):
            st.subheader("Asal data", anchor=False)
            st.markdown("Kaggle, *100,000 UK Used Car Data set* oleh adityadesai13. Pengunggah menyatakan lisensi "
                        "CC0, tetapi situs asal datanya tidak disebut.")
        with st.container(key="kartu_alat", border=True):
            st.subheader("Alat yang dipakai", anchor=False)
            # Sesuai requirements-notebook.txt dan import di kedua notebook
            st.markdown("""
- **Mengolah data**: Python, pandas, NumPy
- **Membuat grafik**: Matplotlib, seaborn
- **Membuat model**: scikit-learn
- **Menjelaskan model**: SHAP
- **Menyimpan model**: joblib
- **Aplikasi**: Streamlit
- **Tempat kerja**: Jupyter Notebook, conda, Git, GitHub
""")

    # Lisensi foto mewajibkan nama fotografer dan tautan ke aslinya
    def kredit(kunci):
        nama, judul = FOTO[kunci]
        tautan = f"[{nama}](https://commons.wikimedia.org/wiki/File:{quote(judul.replace(' ', '_'))})"
        if kunci in PEMBUAT_LAIN:
            pembuat, lisensi, alamat = PEMBUAT_LAIN[kunci]
            tautan += f" (karya {pembuat}, [{lisensi}]({alamat}))"
        return tautan

    with st.container(key="kartu_foto", border=True):
        st.subheader("Foto mobil", anchor=False)
        st.markdown("Karya [Vauxford](https://commons.wikimedia.org/wiki/User:Vauxford) di Wikimedia Commons, lisensi "
                    "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), kecuali yang pembuatnya ditulis "
                    "di daftar. Latarnya kami buang dan diganti; hasil editnya memakai lisensi yang sama.")
        with st.expander(f"Lihat daftar {len(FOTO)} foto"):
            st.caption(", ".join(map(kredit, FOTO)))

with temuan:
    # Temuan utama selebar halaman. Di bawahnya, daftar tahun yang panjang diimbangi dua kartu pendek
    kartu_temuan("pengaruh", "Yang paling memengaruhi taksiran", PENGARUH,
                 "Rata-rata dari 100 mobil, tanpa melihat naik atau turun.")
    with st.container(key="kartu_temuan_rincian", border=True):
        st.subheader("Contoh: apa yang menaikkan dan menurunkan", anchor=False)
        st.markdown("Audi A5 2018, mesin 3,0, semi-otomatis, sudah dipakai 29.683 mil.")
        st.html(grafik_rincian())
    st.markdown("Tiga grafik di bawah memakai **harga tengah** dari 77.948 iklan: separuh lebih murah, "
                "separuh lebih mahal.")
    kiri, kanan = st.columns(2, gap="medium")
    with kiri:
        kartu_temuan("tahun", "Makin baru, makin mahal", PER_TAHUN, rapat=True)
    with kanan:
        kartu_temuan("jarak", "Makin jauh dipakai, makin murah", PER_JARAK)
        kartu_temuan("transmisi", "Matik lebih mahal daripada manual", PER_TRANSMISI,
                     "Belum tentu mahalnya karena matik.")
