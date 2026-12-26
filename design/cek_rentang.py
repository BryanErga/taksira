"""Sumber angka "kisaran acuan" di aplikasi.

Pertanyaannya: seberapa lebar rentang di sekitar taksiran supaya harga iklan yang
sebenarnya cukup sering berada di dalamnya?

Cara menjalankan, dari folder utama project (perlu folder Dataset/, beberapa menit):
    python design/cek_rentang.py

Persiapan data meniru notebook sederhana. Lebar rentang dihitung dari data latih
(tiap baris ditaksir model yang tidak melihatnya), lalu dicek di data uji.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold, train_test_split

SEED = 180915
ROOT = Path(__file__).resolve().parents[1]

# Lebar yang dipakai aplikasi. Hasil data latih di bawah: 9,9% dan 27,9%; mobil sulit sengaja tetap 25%
WIDTH_NORMAL = 0.10
WIDTH_HARD = 0.25


# 1. Data: langkah yang sama dengan notebook sederhana
brands = {"audi": "audi", "bmw": "bmw", "ford": "ford", "hyundi": "hyundai", "merc": "mercedes",
          "skoda": "skoda", "toyota": "toyota", "vauxhall": "vauxhall", "vw": "volkswagen"}
tables = []
for file_name, brand in brands.items():
    table = pd.read_csv(ROOT / "Dataset" / f"{file_name}.csv").rename(columns={"tax(£)": "tax"})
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

saved = joblib.load(ROOT / "models" / "model_sederhana.joblib")
X, y = df[saved["columns"]].copy(), df["price"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED)
for column, values in saved["categories"].items():
    kind = pd.CategoricalDtype(values)
    X_train[column] = X_train[column].astype(kind)
    X_test[column] = X_test[column].where(X_test[column].isin(values)).astype(kind)

test_guess = np.exp(saved["model"].predict(X_test))
actual = y_test.to_numpy()
test_mae = np.abs(test_guess - actual).mean()
test_mape = (np.abs(test_guess - actual) / actual).mean()
print(f"Cek: {len(actual)} baris uji, MAPE {test_mape:.2%}, MAE £{test_mae:.0f} (harus sama dengan notebook)")


# 2. Taksiran data latih, dari model yang tidak melihat baris itu (5-fold)
oof = np.empty(len(y_train))
for fit_rows, check_rows in KFold(n_splits=5, shuffle=True, random_state=SEED).split(X_train):
    model = HistGradientBoostingRegressor(learning_rate=0.05, max_iter=1000, max_leaf_nodes=127,
                                          categorical_features="from_dtype", random_state=SEED)
    model.fit(X_train.iloc[fit_rows], np.log(y_train.iloc[fit_rows]))
    oof[check_rows] = np.exp(model.predict(X_train.iloc[check_rows]))


def hard_rows(features, guess):
    """Mobil yang di aplikasi mendapat peringatan."""
    return np.asarray(features["year"] <= 2010) | (guess < 5000)


train_hard, test_hard = hard_rows(X_train, oof), hard_rows(X_test, test_guess)
relative_gap = np.abs(y_train.to_numpy() / oof - 1)    # jarak harga sebenarnya dari taksiran

print("\nLebar yang memuat 80% data latih:")
print(f"  biasa          ±{np.quantile(relative_gap[~train_hard], 0.80):.1%}  ({(~train_hard).sum()} baris)")
print(f"  berperingatan  ±{np.quantile(relative_gap[train_hard], 0.80):.1%}  ({train_hard.sum()} baris)")


# 3. Cek di data uji: seberapa sering harga sebenarnya masuk rentang
def share_inside(low, high, mask):
    return ((actual >= low) & (actual <= high))[mask].mean()


app_width = np.where(test_hard, WIDTH_HARD, WIDTH_NORMAL)
ways = {
    "± MAE": (test_guess - test_mae, test_guess + test_mae),
    "± MAPE": (test_guess * (1 - test_mape), test_guess * (1 + test_mape)),
    "dipakai aplikasi (dibulatkan £100)": (np.round(test_guess * (1 - app_width), -2),
                                           np.round(test_guess * (1 + app_width), -2)),
}
print(f"\nHarga sebenarnya masuk rentang (data uji: biasa {(~test_hard).sum()}, berperingatan {test_hard.sum()}):")
for name, (low, high) in ways.items():
    print(f"  {name:36s} biasa {share_inside(low, high, ~test_hard):.1%} | "
          f"berperingatan {share_inside(low, high, test_hard):.1%}")


# 4. Contoh: Audi A5 dari notebook 8.2 dan Golf 2009 dari halaman Tentang
print("\nContoh (taksiran -> kisaran acuan):")
for label, guess, width in [("Audi A5 2018", 32443, WIDTH_NORMAL), ("VW Golf 2009", 8370, WIDTH_HARD)]:
    print(f"  {label:22s} £{guess} -> £{round(guess * (1 - width), -2)} sampai £{round(guess * (1 + width), -2)}")
