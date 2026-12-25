"""Resampling transaksi harian dan visualisasi tren dengan moving average."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


KOLOM_WAJIB = {"Tanggal", "Jumlah_Transaksi", "Total_Nilai"}


def analisis_time_series(csv_path: str | Path) -> dict[str, pd.DataFrame]:
    """Agregasikan data harian menjadi mingguan/bulanan dan buat tren 7 hari.

    Hari tanpa baris transaksi dianggap memiliki nilai nol. Confidence interval
    95% adalah pendekatan normal untuk rata-rata rolling tujuh hari.
    """
    data = pd.read_csv(csv_path)
    kolom_hilang = KOLOM_WAJIB.difference(data.columns)
    if kolom_hilang:
        raise ValueError(f"Kolom CSV wajib tidak ditemukan: {sorted(kolom_hilang)}")

    data["Tanggal"] = pd.to_datetime(
        data["Tanggal"], errors="coerce", format="mixed"
    ).dt.normalize()
    for kolom in ("Jumlah_Transaksi", "Total_Nilai"):
        data[kolom] = pd.to_numeric(data[kolom], errors="coerce")
    data = data.dropna(subset=list(KOLOM_WAJIB))
    if data.empty:
        raise ValueError("Tidak ada baris transaksi harian valid.")

    harian = data.groupby("Tanggal")[["Jumlah_Transaksi", "Total_Nilai"]].sum()
    kalender = pd.date_range(harian.index.min(), harian.index.max(), freq="D")
    harian = harian.reindex(kalender, fill_value=0)
    harian.index.name = "Tanggal"

    metrik = ["Jumlah_Transaksi", "Total_Nilai"]
    mingguan = harian[metrik].resample("W").sum()
    bulanan = harian[metrik].resample("MS").sum()
    moving_average = harian[metrik].rolling(window=7, min_periods=7).mean()
    standard_error = (
        harian[metrik].rolling(window=7, min_periods=7).std(ddof=1) / np.sqrt(7)
    )
    batas_bawah = moving_average - 1.96 * standard_error
    batas_atas = moving_average + 1.96 * standard_error

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 1, figsize=(13, 9), sharex=True)
    for ax, kolom, label in zip(
        axes,
        metrik,
        ("Jumlah transaksi", "Total nilai"),
    ):
        ax.plot(harian.index, harian[kolom], alpha=0.35, label="Harian")
        ax.plot(
            moving_average.index,
            moving_average[kolom],
            linewidth=2,
            label="Moving average 7 hari",
        )
        ax.fill_between(
            harian.index,
            batas_bawah[kolom].to_numpy(dtype=float),
            batas_atas[kolom].to_numpy(dtype=float),
            alpha=0.2,
            label="Confidence interval 95%",
        )
        ax.set_ylabel(label)
        ax.legend()
    axes[0].set_title("Tren Transaksi Harian dan Moving Average 7 Hari")
    axes[-1].set_xlabel("Tanggal")
    fig.tight_layout()

    folder_output = Path(__file__).parent
    gambar = folder_output / "tren_transaksi.png"
    fig.savefig(gambar, dpi=150)
    plt.close(fig)
    mingguan.to_csv(folder_output / "transaksi_mingguan.csv")
    bulanan.to_csv(folder_output / "transaksi_bulanan.csv")
    print(f"Resampling mingguan dan bulanan disimpan di: {folder_output}")
    print(f"Grafik tren disimpan ke: {gambar}")
    return {
        "harian": harian,
        "mingguan": mingguan,
        "bulanan": bulanan,
        "moving_average_7_hari": moving_average,
        "batas_bawah_ci": batas_bawah,
        "batas_atas_ci": batas_atas,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "csv_path",
        help="CSV dengan kolom Tanggal, Jumlah_Transaksi, Total_Nilai",
    )
    args = parser.parse_args()
    try:
        hasil = analisis_time_series(args.csv_path)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"Gagal menganalisis time-series: {error}", file=sys.stderr)
        return 1

    print("\nAgregasi mingguan:")
    print(hasil["mingguan"].to_string())
    print("\nAgregasi bulanan:")
    print(hasil["bulanan"].to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
