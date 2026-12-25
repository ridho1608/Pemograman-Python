"""Gabungkan data mahasiswa dan nilai, hitung IPK, lalu visualisasikan."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def analisis_ipk(
    mahasiswa_path: str | Path, nilai_path: str | Path
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hitung IPK sebagai rata-rata aritmetika nilai mata kuliah skala 0-4."""
    mahasiswa = pd.read_csv(mahasiswa_path, dtype={"NIM": "string"})
    nilai = pd.read_csv(nilai_path, dtype={"NIM": "string"})
    kolom_mahasiswa = {"NIM", "Nama", "Prodi"}
    kolom_nilai = {"NIM", "Kode_MK", "Nilai"}
    if kolom_mahasiswa.difference(mahasiswa.columns):
        raise ValueError(
            f"data_mahasiswa.csv harus memiliki kolom: {sorted(kolom_mahasiswa)}"
        )
    if kolom_nilai.difference(nilai.columns):
        raise ValueError(f"data_nilai.csv harus memiliki kolom: {sorted(kolom_nilai)}")
    mahasiswa["NIM"] = mahasiswa["NIM"].str.strip()
    nilai["NIM"] = nilai["NIM"].str.strip()
    if mahasiswa["NIM"].isna().any() or mahasiswa["NIM"].duplicated().any():
        raise ValueError("Kolom NIM pada data mahasiswa harus terisi dan unik.")

    nilai["Nilai"] = pd.to_numeric(nilai["Nilai"], errors="coerce")
    nilai = nilai.dropna(subset=["NIM", "Kode_MK", "Nilai"]).copy()
    if nilai.empty:
        raise ValueError("Tidak ada nilai mata kuliah valid untuk dihitung.")
    if not nilai["Nilai"].between(0, 4).all():
        raise ValueError("Nilai harus berupa bobot angka pada skala 0 sampai 4.")

    ipk = nilai.groupby("NIM", as_index=False)["Nilai"].mean().rename(
        columns={"Nilai": "IPK"}
    )
    hasil = mahasiswa.merge(ipk, on="NIM", how="inner", validate="one_to_one")
    if hasil.empty:
        raise ValueError("Tidak ada NIM yang cocok di kedua file CSV.")
    hasil = hasil.sort_values(["IPK", "NIM"], ascending=[False, True])
    top_10 = hasil.head(10).reset_index(drop=True)

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(data=hasil, x="Prodi", y="IPK", hue="Prodi", legend=False, ax=ax)
    ax.set(title="Distribusi IPK per Program Studi", xlabel="Program studi", ylabel="IPK")
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()

    folder_output = Path(__file__).parent
    gambar = folder_output / "distribusi_ipk_per_prodi.png"
    fig.savefig(gambar, dpi=150)
    plt.close(fig)
    hasil.to_csv(folder_output / "hasil_ipk_mahasiswa.csv", index=False)
    top_10.to_csv(folder_output / "top_10_mahasiswa.csv", index=False)
    print(f"Mahasiswa dengan data nilai: {len(hasil)}")
    print(f"Top-10 disimpan ke: {folder_output / 'top_10_mahasiswa.csv'}")
    print(f"Grafik disimpan ke: {gambar}")
    return hasil, top_10


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_mahasiswa", help="CSV dengan kolom NIM, Nama, Prodi")
    parser.add_argument("data_nilai", help="CSV dengan kolom NIM, Kode_MK, Nilai (0-4)")
    args = parser.parse_args()
    try:
        _, top_10 = analisis_ipk(args.data_mahasiswa, args.data_nilai)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"Gagal menganalisis IPK: {error}", file=sys.stderr)
        return 1

    print("\nTop-10 mahasiswa berdasarkan IPK:")
    print(top_10[["NIM", "Nama", "Prodi", "IPK"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
