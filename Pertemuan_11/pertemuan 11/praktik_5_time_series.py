"""Praktik 5: Analisis time-series transaksi harian + moving average 7 hari."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path


def buat_data_contoh(path="transaksi_harian.csv"):
    if Path(path).exists():
        return
    np.random.seed(42)
    tanggal = pd.date_range("2026-01-01", "2026-12-31", freq="D")
    tren = np.linspace(100, 220, len(tanggal))
    musiman = 30 * np.sin(2 * np.pi * np.arange(len(tanggal)) / 7)
    jumlah = (tren + musiman + np.random.normal(0, 15, len(tanggal))).astype(int)
    df = pd.DataFrame({
        "Tanggal": tanggal,
        "Jumlah_Transaksi": jumlah,
        "Total_Nilai": jumlah * np.random.randint(80_000, 150_000, len(tanggal)),
    })
    df.to_csv(path, index=False)


if __name__ == "__main__":
    buat_data_contoh()
    df = pd.read_csv("transaksi_harian.csv", parse_dates=["Tanggal"])
    df = df.set_index("Tanggal").sort_index()

    mingguan = df.resample("W").sum(numeric_only=True)
    bulanan = df.resample("M").sum(numeric_only=True)
    df["MA_7"] = df["Jumlah_Transaksi"].rolling(window=7).mean()
    df["MA_7_std"] = df["Jumlah_Transaksi"].rolling(window=7).std()

    print("Ringkasan resampling mingguan (5 baris pertama):")
    print(mingguan.head().to_string())
    print("\nRingkasan resampling bulanan:")
    print(bulanan.to_string())

    plt.figure(figsize=(14, 6))
    plt.plot(df.index, df["Jumlah_Transaksi"], alpha=0.4, label="Transaksi harian")
    plt.plot(df.index, df["MA_7"], color="red", linewidth=2, label="Moving average 7 hari")
    plt.fill_between(df.index, df["MA_7"] - df["MA_7_std"], df["MA_7"] + df["MA_7_std"],
                     color="red", alpha=0.15, label="Interval ±1 standar deviasi")
    plt.title("Tren Jumlah Transaksi Harian dan Moving Average 7 Hari")
    plt.xlabel("Tanggal")
    plt.ylabel("Jumlah Transaksi")
    plt.legend()
    plt.tight_layout()
    plt.savefig("tren_transaksi.png", dpi=150)
    print("\nVisualisasi disimpan ke tren_transaksi.png")
