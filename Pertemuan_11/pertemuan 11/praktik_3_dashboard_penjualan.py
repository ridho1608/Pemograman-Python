"""Praktik 3: Fungsi analisis_data() — dashboard penjualan 2x2."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def buat_data_contoh(path="data_penjualan.csv"):
    if Path(path).exists():
        return
    np.random.seed(42)
    tanggal = pd.date_range("2026-01-01", "2026-12-31", freq="D")
    kategori = ["Elektronik", "Pakaian", "Makanan", "Buku", "Olahraga"]
    baris = []
    for t in tanggal:
        for _ in range(np.random.randint(5, 15)):
            kat = np.random.choice(kategori)
            baris.append({
                "Tanggal": t,
                "Kategori": kat,
                "Jumlah": int(np.random.randint(1, 10)),
                "Harga": int(np.random.randint(50_000, 2_000_000)),
            })
    df = pd.DataFrame(baris)
    # Sengaja sisipkan missing values dan duplikat untuk dibersihkan
    df.loc[np.random.choice(df.index, 20), "Harga"] = np.nan
    df = pd.concat([df, df.head(10)], ignore_index=True)
    df.to_csv(path, index=False)


def analisis_data(csv_path):
    """Membaca CSV penjualan, membersihkan data, dan membuat dashboard 2x2."""
    df = pd.read_csv(csv_path, parse_dates=["Tanggal"])
    print(f"Data awal: {len(df)} baris")

    df = df.drop_duplicates()
    df = df.dropna(subset=["Tanggal", "Kategori", "Jumlah", "Harga"])
    df["Pendapatan"] = df["Jumlah"] * df["Harga"]
    print(f"Data bersih: {len(df)} baris")

    per_bulan = df.groupby(df["Tanggal"].dt.to_period("M"))["Pendapatan"].sum()
    per_kategori = df.groupby("Kategori")["Pendapatan"].sum().sort_values(ascending=False)

    print("\nTotal pendapatan per bulan:")
    print(per_bulan.to_string())
    print("\nTotal pendapatan per kategori:")
    print(per_kategori.to_string())

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    per_bulan.index = per_bulan.index.astype(str)
    sns.lineplot(x=per_bulan.index, y=per_bulan.values, marker="o", ax=axes[0, 0])
    axes[0, 0].set_title("Total Pendapatan per Bulan")
    axes[0, 0].tick_params(axis="x", rotation=45)

    sns.barplot(x=per_kategori.index, y=per_kategori.values, ax=axes[0, 1],
                hue=per_kategori.index, legend=False)
    axes[0, 1].set_title("Total Pendapatan per Kategori")

    sns.boxplot(data=df, x="Kategori", y="Pendapatan", ax=axes[1, 0],
                hue="Kategori", legend=False)
    axes[1, 0].set_title("Distribusi Pendapatan per Transaksi")
    axes[1, 0].tick_params(axis="x", rotation=30)

    jumlah_per_kategori = df["Kategori"].value_counts()
    axes[1, 1].pie(jumlah_per_kategori, labels=jumlah_per_kategori.index,
                   autopct="%1.1f%%", startangle=90)
    axes[1, 1].set_title("Proporsi Jumlah Transaksi per Kategori")

    plt.tight_layout()
    plt.savefig("dashboard_penjualan.png", dpi=150)
    print("\nDashboard disimpan ke dashboard_penjualan.png")
    return df


if __name__ == "__main__":
    buat_data_contoh()
    analisis_data("data_penjualan.csv")
