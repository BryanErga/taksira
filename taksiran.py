"""Hitungan taksiran harga. Tidak memakai Streamlit, supaya bisa diuji sendiri."""
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BERKAS_MODEL = Path(__file__).parent / "models" / "model_sederhana.joblib"
# mpg dan pajak yang lazim (median data latih), dan banyaknya iklan. Sumber: design/hitung_angka_lazim.py
BERKAS_LAZIM = Path(__file__).parent / "models" / "angka_lazim.csv"
# Dari yang paling mirip ke yang paling longgar: dipakai kalau tidak ada mobil yang sama persis
KUNCI_LAZIM = [["brand", "model", "engineSize", "fuelType", "year"], ["brand", "model", "engineSize", "fuelType"],
               ["brand", "model"], ["brand"]]

# Lebar kisaran acuan. Sumber: design/cek_rentang.py. Lebar yang memuat 80% data latih: 9,9% dan 27,9%.
# Mobil sulit sengaja tetap 25%, jadi peluangnya ditulis lebih rendah: "sekitar 3 dari 4".
# Kalau model dilatih ulang, hitung lagi lalu ubah di sini.
LEBAR_BIASA = 0.10
LEBAR_SULIT = 0.25
# Seberapa sering harga iklan asli masuk kisaran di data uji (design/cek_rentang.py)
PELUANG_BIASA = "8 dari 10"
PELUANG_SULIT = "sekitar 3 dari 4"
# Tipe dengan iklan latih kurang dari ini dianggap jarang: kisarannya ikut dilebarkan (notebook sederhana 7.5)
MIN_IKLAN = 20


def muat_model():
    return joblib.load(BERKAS_MODEL)


def _kunci(car, kolom):
    return tuple(round(float(car[k]), 1) if k == "engineSize" else int(car[k]) if k == "year" else car[k]
                 for k in kolom)


def muat_lazim():
    hasil = {}
    for baris in pd.read_csv(BERKAS_LAZIM).to_dict("records"):
        # Kolom yang kosong di berkas menandakan tingkat yang lebih longgar
        kolom = next(k for k in KUNCI_LAZIM if all(pd.notna(baris[nama]) for nama in k))
        hasil[_kunci(baris, kolom)] = (round(float(baris["mpg"]), 1), int(baris["tax"]))
    return hasil


def angka_lazim(lazim, car):
    """(mpg, pajak) yang lazim untuk mobil ini."""
    for kolom in KUNCI_LAZIM:
        kunci = _kunci(car, kolom)
        if kunci in lazim:
            return lazim[kunci]


def muat_tipe_jarang():
    """{(merek, tipe)} yang iklannya kurang dari MIN_IKLAN di data latih."""
    tabel = pd.read_csv(BERKAS_LAZIM)
    per_tipe = tabel[tabel["model"].notna() & tabel["engineSize"].isna()]
    jarang = per_tipe[per_tipe["iklan"] < MIN_IKLAN]
    return set(zip(jarang["brand"], jarang["model"]))


def ada_di_data(lazim, car):
    """True kalau tipe, ukuran mesin, dan bahan bakar ini pernah muncul bersamaan di data latih."""
    return _kunci(car, KUNCI_LAZIM[1]) in lazim


def rentang_tahun(lazim):
    """{(merek, tipe): (tahun tertua, tahun terbaru)} dari iklan data latih."""
    rentang = {}
    for kunci in lazim:
        if len(kunci) == len(KUNCI_LAZIM[0]):  # hanya tingkat yang paling rinci memuat tahun
            merek, tipe, tahun = kunci[0], kunci[1], kunci[-1]
            awal, akhir = rentang.get((merek, tipe), (tahun, tahun))
            rentang[merek, tipe] = (min(awal, tahun), max(akhir, tahun))
    return rentang


def tahun_di_data(rentang, car):
    """True kalau tahunnya tidak lebih lama atau lebih baru daripada semua iklan tipe ini."""
    awal, akhir = rentang.get((car["brand"], car["model"]), (None, None))
    return awal is not None and awal <= int(car["year"]) <= akhir


def baca_bulat(teks):
    """'30000', '30.000', '30,000', atau '30 000' menjadi 30000. None kalau bukan bilangan bulat."""
    teks = teks.replace(" ", "")
    # Titik atau koma hanya diterima sebagai pemisah ribuan: tepat tiga angka sesudahnya
    if not re.fullmatch(r"[0-9]+|[0-9]{1,3}([.,][0-9]{3})+", teks):
        return None
    return int(teks.replace(".", "").replace(",", ""))


def baca_desimal(teks):
    """'1,5' atau '1.5' menjadi 1.5. None kalau bukan angka."""
    teks = teks.strip()
    if not re.fullmatch(r"[0-9]+([.,][0-9]+)?", teks):
        return None
    return float(teks.replace(",", "."))


def predict_price(saved, car):
    """Sama dengan bagian 8.2 notebook sederhana."""
    row = pd.DataFrame([car])[saved["columns"]]
    for column, values in saved["categories"].items():
        row[column] = row[column].where(row[column].isin(values)).astype(pd.CategoricalDtype(values))
    prediction = saved["model"].predict(row)[0]
    return np.exp(prediction) if saved["use_log"] else prediction


def taksir(saved, car, dikenal=True):
    """Kembalikan harga, batas bawah, batas atas, dan apakah mobil ini tua atau murah (sulit ditaksir).

    dikenal=False berarti iklan seperti isian ini belum ada atau hanya sedikit di data latih: kisarannya ikut dilebarkan.
    """
    harga = float(predict_price(saved, car))
    sulit = bool(car["year"] <= 2010 or harga < 5000)
    lebar = LEBAR_SULIT if sulit or not dikenal else LEBAR_BIASA
    return harga, round(harga * (1 - lebar), -2), round(harga * (1 + lebar), -2), sulit


def pound(angka):
    """19548.3 menjadi £19.548."""
    return f"£{angka:,.0f}".replace(",", ".")


def angka_id(angka, desimal=0):
    """Angka gaya Indonesia: titik untuk ribuan, koma untuk desimal."""
    return f"{angka:,.{desimal}f}".translate(str.maketrans(",.", ".,"))
