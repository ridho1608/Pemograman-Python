"""Praktik 6: Fungsi generate_report() — pipeline data lengkap."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def buat_data_contoh(path="data_operasional.csv"):
    if Path(path).exists():
        return
    np.random.seed(42)
    n = 300
    df = pd.DataFrame({
        "Departemen": np.random.choice(["IT", "Keuangan", "SDM", "Pemasaran"], n),
        "Gaji": np.random.normal(10_000_000, 2_500_000, n).round(0),
        "Masa_Kerja": np.random.randint(1, 20, n),
        "Skor_Kinerja": np.random.normal(80, 10, n).round(1),
        "Jam_Lembur": np.random.randint(0, 40, n),
    })
    df.loc[np.random.choice(df.index, 15), "Gaji"] = np.nan
    df = pd.concat([df, df.head(5)], ignore_index=True)
    df.to_csv(path, index=False)


def generate_report(data_path, output_dir):
    """Pipeline lengkap: baca, bersihkan, analisis, laporan visual + summary."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    ringkasan = []

    try:
        df = pd.read_csv(data_path)
    except FileNotFoundError:
        return f"Error: file {data_path} tidak ditemukan."
    except pd.errors.ParserError as e:
        return f"Error: gagal membaca CSV ({e})."

    ringkasan.append(f"Data awal: {len(df)} baris, {len(df.columns)} kolom")

    # Pembersihan: duplikat, missing values, tipe data
    df = df.drop_duplicates()
    kolom_numerik = df.select_dtypes(include="number").columns
    for kolom in kolom_numerik:
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
        df[kolom] = df[kolom].fillna(df[kolom].median())
    ringkasan.append(f"Data bersih: {len(df)} baris")

    # Analisis deskriptif
    ringkasan.append("\nStatistik deskriptif:")
    ringkasan.append(df.describe().round(2).to_string())

    # Grouping
    if "Departemen" in df.columns:
        agregat = df.groupby("Departemen")[list(kolom_numerik)].mean().round(2)
        ringkasan.append("\nRata-rata per departemen:")
        ringkasan.append(agregat.to_string())

    # Visualisasi 1: heatmap korelasi
    plt.figure(figsize=(8, 6))
    sns.heatmap(df[kolom_numerik].corr(), annot=True, cmap="coolwarm", fmt=".2f")
    plt.title("Heatmap Korelasi")
    plt.tight_layout()
    plt.savefig(output_dir / "heatmap_korelasi.png", dpi=150)
    plt.close()

    # Visualisasi 2: pairplot
    pair = sns.pairplot(df, hue="Departemen" if "Departemen" in df.columns else None)
    pair.savefig(output_dir / "pairplot.png", dpi=150)
    plt.close("all")

    # Visualisasi 3: bar plot agregasi
    if "Departemen" in df.columns and len(kolom_numerik) > 0:
        plt.figure(figsize=(9, 5))
        agregat[kolom_numerik[0]].plot(kind="bar", color="#2E86AB")
        plt.title(f"Rata-rata {kolom_numerik[0]} per Departemen")
        plt.ylabel(kolom_numerik[0])
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig(output_dir / "bar_agregasi.png", dpi=150)
        plt.close()

    teks = "\n".join(ringkasan)
    (output_dir / "summary.txt").write_text(teks, encoding="utf-8")
    return teks


if __name__ == "__main__":
    buat_data_contoh()
    print(generate_report("data_operasional.csv", "laporan"))
    print("\nLaporan visual dan summary.txt tersimpan di folder laporan/")
