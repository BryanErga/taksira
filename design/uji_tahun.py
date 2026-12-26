"""Sumber keputusan peringatan tahun: seberapa meleset taksiran untuk tahun yang tidak ada di data?

Tidak ada harga asli untuk mobil seperti itu, jadi keadaannya ditiru: pada sebagian tipe, semua iklan
lama (atau baru) dibuang dari data latih, model dilatih ulang, lalu mobil uji di tahun itu ditaksir.
Juga dihitung untuk mobil uji yang gabungan tipe, mesin, dan bahan bakarnya tidak ada di data latih,
dan untuk mobil uji dari tipe yang iklannya sedikit.

Cara menjalankan, dari folder utama project (perlu folder Dataset/, beberapa menit):
    python design/uji_tahun.py
Folder data boleh ditunjuk sendiri:
    python design/uji_tahun.py lokasi/Dataset

Tidak menulis atau mengubah berkas apa pun.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import train_test_split

SEED = 180915
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from taksiran import LEBAR_BIASA, LEBAR_SULIT, ada_di_data, muat_lazim, muat_model, rentang_tahun, tahun_di_data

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
train, test = train_test_split(df, test_size=0.2, random_state=SEED)


def fitur(mobil):
    baris = mobil[saved["columns"]].copy()
    for column, values in saved["categories"].items():
        baris[column] = baris[column].where(baris[column].isin(values)).astype(pd.CategoricalDtype(values))
    return baris


def latih(data):
    """Model dengan pengaturan yang sama persis, dilatih pada data yang diberikan."""
    return clone(saved["model"]).fit(fitur(data), np.log(data["price"]))


def tipe(mobil):
    return mobil["brand"] + " " + mobil["model"]


model_penuh = latih(train)
tebakan = np.exp(model_penuh.predict(fitur(test)))
print(f"Cek: latih ulang meleset {(np.abs(tebakan - test['price']) / test['price']).mean():.2%} (harus sama dengan notebook)")


# 2. Tiru tahun di luar data: lima kelompok tipe, bergantian kehilangan iklan lama atau barunya
def tiru(dibuang, tersisa):
    """dibuang(tahun): iklan yang disembunyikan. tersisa(tahun): iklan yang harus masih dipunyai tipe itu."""
    calon = sorted(set(tipe(test[dibuang(test["year"])])) & set(tipe(train[tersisa(train["year"])])))
    hasil = []
    for kelompok in np.array_split(np.random.default_rng(SEED).permutation(calon), 5):
        kena = set(kelompok)
        model = latih(train[~(tipe(train).isin(kena) & dibuang(train["year"]))])
        uji = test[tipe(test).isin(kena) & dibuang(test["year"])].copy()
        uji["disembunyikan"] = np.exp(model.predict(fitur(uji)))
        uji["ada"] = np.exp(model_penuh.predict(fitur(uji)))
        hasil.append(uji)
    hasil = pd.concat(hasil)
    print(f"tipe yang diuji: {len(calon)} | mobil uji: {len(hasil)}")
    return hasil


def lapor(nama, mobil):
    print(f"  {nama} ({len(mobil)} mobil)")
    for label, kolom in (("tahun itu ada di data", "ada"), ("tahun itu disembunyikan", "disembunyikan")):
        meleset = (np.abs(mobil[kolom] - mobil["price"]) / mobil["price"]).mean()
        jarak = np.abs(mobil["price"] - mobil[kolom]) / mobil[kolom]
        print(f"    {label:24s} meleset {meleset:5.1%} | masuk ±{LEBAR_BIASA:.0%}: {(jarak <= LEBAR_BIASA).mean():5.1%}"
              f" | masuk ±{LEBAR_SULIT:.0%}: {(jarak <= LEBAR_SULIT).mean():5.1%}"
              f" | ditaksir terlalu rendah {(mobil[kolom] < mobil['price']).mean():.0%}")


print("\nMobil LEBIH LAMA daripada iklan tipe itu (iklan 2014 ke bawah disembunyikan)")
lama = tiru(lambda tahun: tahun <= 2014, lambda tahun: tahun >= 2015)
lapor("2014", lama[lama["year"] == 2014])
lapor("2013", lama[lama["year"] == 2013])
lapor("2012 ke bawah", lama[lama["year"] <= 2012])

print("\nMobil LEBIH BARU daripada iklan tipe itu (iklan 2018 ke atas disembunyikan)")
baru = tiru(lambda tahun: tahun >= 2018, lambda tahun: tahun <= 2017)
for tahun in (2018, 2019, 2020):
    lapor(str(tahun), baru[baru["year"] == tahun])


# 3. Gabungan tipe, mesin, dan bahan bakar yang tidak ada di data latih (tidak perlu ditiru)
lazim = muat_lazim()
asing = np.array([not ada_di_data(lazim, mobil) for mobil in test.to_dict("records")])
jarak = np.abs(test["price"] - tebakan)[asing] / tebakan[asing]
print(f"\nGabungan tidak dikenal: {asing.sum()} mobil uji | meleset "
      f"{(np.abs(tebakan - test['price']) / test['price'])[asing].mean():.1%} | masuk ±{LEBAR_BIASA:.0%}: "
      f"{(jarak <= LEBAR_BIASA).sum()} | masuk ±{LEBAR_SULIT:.0%}: {(jarak <= LEBAR_SULIT).sum()}")


# 4. Tipe yang iklannya sedikit, di antara mobil uji yang tidak mendapat kotak merah
rentang = rentang_tahun(lazim)
tanpa_kotak = np.array([not a and tahun_di_data(rentang, m) and m["year"] > 2010 and h >= 5000
                        for a, m, h in zip(asing, test.to_dict("records"), tebakan)])
jumlah = tipe(train).value_counts()
iklan = tipe(test).map(jumlah).fillna(0).to_numpy()
semua_jarak = (np.abs(test["price"] - tebakan) / tebakan).to_numpy()
print("\nMenurut banyaknya iklan latih per tipe (mobil uji tanpa kotak merah)")
for bawah, atas, nama in ((0, 20, "kurang dari 20"), (20, 100, "20 sampai 99"), (100, np.inf, "100 atau lebih")):
    pilih = tanpa_kotak & (iklan >= bawah) & (iklan < atas)
    print(f"  {nama:16s} {pilih.sum():5d} mobil | masuk ±{LEBAR_BIASA:.0%}: {(semua_jarak[pilih] <= LEBAR_BIASA).mean():.1%}")
