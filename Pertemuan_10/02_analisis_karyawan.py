"""Analisis dan visualisasi data 50 karyawan sintetis."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def buat_data_karyawan() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    departemen = ["IT", "Keuangan", "Pemasaran", "Operasional", "SDM"]
    tahun_sekarang = pd.Timestamp.now().year
    return pd.DataFrame(
        {
            "NIP": [f"{2024000001 + i}" for i in range(50)],
            "Nama": [f"Karyawan {i:02d}" for i in range(1, 51)],
            "Departemen": rng.choice(departemen, size=50),
            "Gaji": rng.integers(4_000_000, 15_000_001, size=50),
            "Tahun_Masuk": rng.integers(2005, tahun_sekarang + 1, size=50),
        }
    )


def main() -> None:
    karyawan = buat_data_karyawan()
    karyawan["Masa_Kerja"] = pd.Timestamp.now().year - karyawan["Tahun_Masuk"]
    rata_gaji = karyawan.groupby("Departemen", as_index=False)["Gaji"].mean()
    tertinggi = karyawan.loc[karyawan["Gaji"].idxmax()]

    print("Rata-rata gaji per departemen:")
    print(rata_gaji.to_string(index=False, formatters={"Gaji": "Rp{:,.0f}".format}))
    print(
        "\nGaji tertinggi: "
        f"{tertinggi['Nama']} ({tertinggi['Departemen']}), "
        f"Rp{tertinggi['Gaji']:,.0f}"
    )
    print("\nDistribusi masa kerja (tahun):")
    print(karyawan["Masa_Kerja"].describe().round(1).to_string())

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.barplot(
        data=rata_gaji,
        x="Departemen",
        y="Gaji",
        hue="Departemen",
        legend=False,
        ax=axes[0],
        palette="viridis",
    )
    axes[0].set(title="Rata-rata Gaji per Departemen", xlabel="", ylabel="Gaji (Rp)")
    axes[0].tick_params(axis="x", rotation=25)

    sns.boxplot(
        data=karyawan,
        x="Departemen",
        y="Masa_Kerja",
        hue="Departemen",
        legend=False,
        ax=axes[1],
        palette="Set2",
    )
    axes[1].set(title="Distribusi Masa Kerja", xlabel="", ylabel="Masa kerja (tahun)")
    axes[1].tick_params(axis="x", rotation=25)
    fig.tight_layout()

    output = Path(__file__).with_name("analisis_karyawan.png")
    fig.savefig(output, dpi=150)
    plt.close(fig)
    karyawan.drop(columns="Masa_Kerja").to_csv(
        Path(__file__).with_name("data_karyawan.csv"), index=False
    )
    print(f"\nGrafik disimpan ke: {output}")


if __name__ == "__main__":
    main()
