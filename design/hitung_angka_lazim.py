"""Sumber models/angka_lazim.csv: mpg dan pajak jalan yang lazim, untuk contoh isian di aplikasi,
dan banyaknya iklan latih, untuk peringatan tipe yang jarang diiklankan.

Kebanyakan orang tidak hafal mpg dan pajak mobilnya. Aplikasi menampilkan median mobil serupa di
data latih sebagai contoh di kotak isian, lalu skrip ini mengukur seberapa besar akurasi yang
hilang kalau pengguna menyalin contoh itu, bukan angka asli mobilnya.

Cara menjalankan, dari folder utama project (perlu folder Dataset/):
    python design/hitung_angka_lazim.py
Folder data boleh ditunjuk sendiri:
    python design/hitung_angka_lazim.py lokasi/Dataset
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

SEED = 180915
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from taksiran import BERKAS_LAZIM, KUNCI_LAZIM, LEBAR_BIASA, LEBAR_SULIT, ada_di_data, angka_lazim, muat_lazim, muat_model, muat_tipe_jarang, rentang_tahun, tahun_di_data

DATASET = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Dataset"


# 1. Data: langkah dan pembagian yang sama dengan notebook sederhana
brands = {"audi": "audi", "bmw": "bmw", "ford": "ford", "hyundi": "hyundai", "merc": "mercedes",
          "skoda": "skoda", "toyota": "toyota", "vauxhall": "vauxhall", "vw": "volkswagen"}
tables = []
for file_name, brand in brands.items():
    table = pd.read_csv(DATASET / f"{file_name}.csv").rename(columns={"tax(£)": "tax"})
    table["brand"] = brand
    tables.append(table)
df = pd.concat(tables, ignore_index=True)
df["model"] = df["model"].str.strip()
df["fuelType"] = df["fuelType"].replace("Electric", "Hybrid")

df = df.drop_duplicates()
df = df[df["year"].between(1990, 2020)]
df = df[(df["engineSize"] > 0) | ((df["brand"] == "bmw") & (df["model"] == "i3"))]
df = df[df["mpg"] >= 10]
df = df[df["transmission"] != "Other"].reset_index(drop=True)

saved = muat_model()
X_train, X_test, _, y_test = train_test_split(df[saved["columns"]], df["price"], test_size=0.2, random_state=SEED)


# 2. Median mpg dan pajak per kelompok, dan banyaknya iklan, hanya dari data latih
tabel = []
for kolom in KUNCI_LAZIM:
    kelompok = X_train.groupby(kolom)
    median = kelompok[["mpg", "tax"]].median()
    median["iklan"] = kelompok.size()
    tabel.append(median.reset_index())
tabel = pd.concat(tabel, ignore_index=True)[KUNCI_LAZIM[0] + ["mpg", "tax", "iklan"]]
tabel["mpg"] = tabel["mpg"].round(1)
tabel["tax"] = tabel["tax"].round().astype(int)
tabel["year"] = tabel["year"].astype("Int64")  # tahun tetap bilangan bulat walau ada baris kosong
tabel.to_csv(BERKAS_LAZIM, index=False, lineterminator="\n")
print(f"{BERKAS_LAZIM.name}: {len(tabel)} baris dari {len(X_train)} baris latih")


# 3. Di data uji: bandingkan isian asli dengan isian otomatis
def ukur(nama, mobil):
    baris = mobil.copy()
    for column, values in saved["categories"].items():
        baris[column] = baris[column].where(baris[column].isin(values)).astype(pd.CategoricalDtype(values))
    tebakan = np.exp(saved["model"].predict(baris[saved["columns"]]))
    asli = y_test.to_numpy()
    meleset = (np.abs(tebakan - asli) / asli).mean()
    sulit = (mobil["year"].to_numpy() <= 2010) | (tebakan < 5000)
    lebar = np.where(sulit, LEBAR_SULIT, LEBAR_BIASA)
    kena = (asli >= np.round(tebakan * (1 - lebar), -2)) & (asli <= np.round(tebakan * (1 + lebar), -2))
    print(f"{nama:28s} meleset {meleset:.2%} | harga asli di dalam kisaran: "
          f"biasa {kena[~sulit].mean():.1%}, mobil sulit {kena[sulit].mean():.1%}")


lazim = muat_lazim()  # dibaca lewat fungsi yang sama dengan aplikasi


def isi_otomatis(tabel_lazim):
    return pd.DataFrame([angka_lazim(tabel_lazim, mobil) for mobil in X_test.to_dict("records")],
                        columns=["mpg", "tax"], index=X_test.index)


otomatis = isi_otomatis(lazim)
# Pembanding: kalau dicocokkan per tipe saja (kunci pendek: merek+tipe, lalu merek)
per_tipe = isi_otomatis({kunci: nilai for kunci, nilai in lazim.items() if len(kunci) <= 2})
ukur("mpg dan pajak asli", X_test)
ukur("dua-duanya otomatis", X_test.assign(mpg=otomatis["mpg"], tax=otomatis["tax"]))
ukur("hanya mpg otomatis", X_test.assign(mpg=otomatis["mpg"]))
ukur("hanya pajak otomatis", X_test.assign(tax=otomatis["tax"]))
ukur("otomatis per tipe saja", X_test.assign(mpg=per_tipe["mpg"], tax=per_tipe["tax"]))
ukur("contoh lama Golf 47,1/145", X_test.assign(mpg=47.1, tax=145))

# 4. Seberapa sering mobil asli kena peringatan "belum ada" atau "hanya sedikit" di data kami
rentang = rentang_tahun(lazim)
uji = X_test.to_dict("records")
kombinasi = [not ada_di_data(lazim, mobil) for mobil in uji]
tahun = [not tahun_di_data(rentang, mobil) for mobil in uji]
tipe_jarang = muat_tipe_jarang()
jarang = [(mobil["brand"], mobil["model"]) in tipe_jarang for mobil in uji]
print(f"tipe jarang: {len(tipe_jarang)} tipe")
for nama, kena in (("kombinasi tidak dikenal", sum(kombinasi)), ("tahun di luar data", sum(tahun)),
                   ("salah satu atau keduanya", sum(a or b for a, b in zip(kombinasi, tahun))),
                   ("tipe jarang", sum(jarang)),
                   ("ketiganya digabung", sum(a or b or c for a, b, c in zip(kombinasi, tahun, jarang)))):
    print(f"kena peringatan {nama}: {kena} dari {len(uji)} iklan uji ({kena / len(uji):.2%})")
