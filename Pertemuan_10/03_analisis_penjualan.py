"""Pembersihan data penjualan dan pembuatan dashboard visual 2x2."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


KOLOM_WAJIB = {"Tanggal", "Kategori_Produk", "Pendapatan"}


def analisis_data(csv_path: str | Path) -> dict[str, pd.DataFrame]:
    """Bersihkan CSV penjualan dan hitung pendapatan per bulan dan kategori.

    CSV wajib memiliki kolom Tanggal, Kategori_Produk, dan Pendapatan.
    Baris tanpa nilai yang dapat digunakan atau dengan tanggal/nilai tidak
    valid dikeluarkan. Hasil agregasi dan data bersih dikembalikan sebagai
    dictionary DataFrame.
    """
    data = pd.read_csv(csv_path)
    kolom_hilang = KOLOM_WAJIB.difference(data.columns)
    if kolom_hilang:
        raise ValueError(f"Kolom CSV wajib tidak ditemukan: {sorted(kolom_hilang)}")

    data = data.drop_duplicates().copy()
    data["Tanggal"] = pd.to_datetime(
        data["Tanggal"], errors="coerce", format="mixed"
    )
    data["Pendapatan"] = pd.to_numeric(data["Pendapatan"], errors="coerce")
    data["Kategori_Produk"] = data["Kategori_Produk"].astype("string").str.strip()
    data = data.dropna(subset=list(KOLOM_WAJIB))
    data = data.loc[data["Kategori_Produk"].ne("")].copy()
    data = data.drop_duplicates()
    if data.empty:
        raise ValueError("Tidak ada baris penjualan valid setelah pembersihan.")

    data["Bulan"] = data["Tanggal"].dt.to_period("M").dt.to_timestamp()
    per_bulan = (
        data.groupby("Bulan", as_index=False)["Pendapatan"]
        .sum()
        .sort_values("Bulan")
    )
    per_kategori = (
        data.groupby("Kategori_Produk", as_index=False)["Pendapatan"]
        .sum()
        .sort_values("Pendapatan", ascending=False)
    )

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    sns.barplot(
        data=per_bulan,
        x="Bulan",
        y="Pendapatan",
        ax=axes[0, 0],
        color="steelblue",
    )
    axes[0, 0].set(title="Pendapatan per Bulan", xlabel="Bulan", ylabel="Pendapatan")
    axes[0, 0].tick_params(axis="x", rotation=35)

    sns.barplot(
        data=per_kategori,
        x="Kategori_Produk",
        y="Pendapatan",
        hue="Kategori_Produk",
        legend=False,
        ax=axes[0, 1],
        palette="viridis",
    )
    axes[0, 1].set(
        title="Pendapatan per Kategori",
        xlabel="Kategori produk",
        ylabel="Pendapatan",
    )
    axes[0, 1].tick_params(axis="x", rotation=35)

    sns.lineplot(
        data=per_bulan,
        x="Bulan",
        y="Pendapatan",
        marker="o",
        ax=axes[1, 0],
    )
    axes[1, 0].set(title="Tren Pendapatan Bulanan", xlabel="Bulan", ylabel="Pendapatan")
    axes[1, 0].tick_params(axis="x", rotation=35)

    sns.histplot(data=data, x="Pendapatan", bins=20, ax=axes[1, 1], color="teal")
    axes[1, 1].set(
        title="Distribusi Pendapatan Transaksi",
        xlabel="Pendapatan",
        ylabel="Jumlah transaksi",
    )
    fig.tight_layout()

    output = Path(__file__).with_name("dashboard_penjualan.png")
    fig.savefig(output, dpi=150)
    plt.close(fig)
    print(f"Baris valid: {len(data)}")
    print(f"Total pendapatan: {data['Pendapatan'].sum():,.2f}")
    print(f"Dashboard disimpan ke: {output}")
    return {
        "data_bersih": data,
        "pendapatan_per_bulan": per_bulan,
        "pendapatan_per_kategori": per_kategori,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", help="CSV dengan kolom Tanggal, Kategori_Produk, Pendapatan")
    args = parser.parse_args()
    try:
        hasil = analisis_data(args.csv_path)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"Gagal menganalisis data penjualan: {error}", file=sys.stderr)
        return 1

    print("\nPendapatan per bulan:")
    print(hasil["pendapatan_per_bulan"].to_string(index=False))
    print("\nPendapatan per kategori:")
    print(hasil["pendapatan_per_kategori"].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
