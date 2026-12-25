"""Praktik 4: Merge mahasiswa & nilai, hitung IPK, top-10, distribusi per prodi."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def buat_data_contoh():
    if Path("data_mahasiswa.csv").exists() and Path("data_nilai.csv").exists():
        return
    np.random.seed(42)
    prodi = ["Sistem Informasi", "Teknik Informatika", "Manajemen"]
    mahasiswa = pd.DataFrame({
        "NIM": [f"2024{i:06d}" for i in range(1, 61)],
        "Nama": [f"Mahasiswa {i}" for i in range(1, 61)],
        "Prodi": np.random.choice(prodi, 60),
    })
    mata_kuliah = ["MK01", "MK02", "MK03", "MK04", "MK05", "MK06"]
    baris = []
    for nim in mahasiswa["NIM"]:
        for mk in mata_kuliah:
            baris.append({"NIM": nim, "Kode_MK": mk,
                          "Nilai": round(float(np.clip(np.random.normal(3.2, 0.5), 0, 4)), 2)})
    mahasiswa.to_csv("data_mahasiswa.csv", index=False)
    pd.DataFrame(baris).to_csv("data_nilai.csv", index=False)


if __name__ == "__main__":
    buat_data_contoh()
    mahasiswa = pd.read_csv("data_mahasiswa.csv", dtype={"NIM": str})
    nilai = pd.read_csv("data_nilai.csv", dtype={"NIM": str})

    gabungan = pd.merge(mahasiswa, nilai, on="NIM", how="inner")
    ipk = (gabungan.groupby(["NIM", "Nama", "Prodi"])["Nilai"]
           .mean().reset_index().rename(columns={"Nilai": "IPK"}))
    ipk["IPK"] = ipk["IPK"].round(2)

    print("Top-10 mahasiswa berdasarkan IPK:")
    print(ipk.nlargest(10, "IPK").to_string(index=False))

    print("\nRata-rata IPK per prodi:")
    print(ipk.groupby("Prodi")["IPK"].mean().round(2).to_string())

    plt.figure(figsize=(10, 6))
    sns.boxplot(data=ipk, x="Prodi", y="IPK", hue="Prodi", legend=False)
    sns.stripplot(data=ipk, x="Prodi", y="IPK", color="black", alpha=0.4, size=4)
    plt.title("Distribusi IPK per Program Studi")
    plt.tight_layout()
    plt.savefig("distribusi_ipk.png", dpi=150)
    print("\nVisualisasi disimpan ke distribusi_ipk.png")
