"""Praktik 2: Analisis 50 karyawan (Pandas) + bar plot & box plot (Seaborn)."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

np.random.seed(42)
departemen = ["IT", "Keuangan", "SDM", "Pemasaran", "Operasional"]
gaji_dasar = {"IT": 12_000_000, "Keuangan": 10_000_000, "SDM": 8_500_000,
              "Pemasaran": 9_000_000, "Operasional": 8_000_000}

data = []
for i in range(1, 51):
    dept = np.random.choice(departemen)
    data.append({
        "NIP": f"K{i:03d}",
        "Nama": f"Karyawan {i}",
        "Departemen": dept,
        "Gaji": int(np.random.normal(gaji_dasar[dept], 1_500_000)),
        "Tahun_Masuk": int(np.random.randint(2015, 2026)),
    })
df = pd.DataFrame(data)
df["Masa_Kerja"] = 2026 - df["Tahun_Masuk"]

print("Rata-rata gaji per departemen:")
print(df.groupby("Departemen")["Gaji"].mean().round(0).to_string())

tertinggi = df.loc[df["Gaji"].idxmax()]
print(f"\nGaji tertinggi: {tertinggi['Nama']} ({tertinggi['Departemen']}) "
      f"sebesar Rp{tertinggi['Gaji']:,}")

print("\nDistribusi masa kerja (tahun):")
print(df["Masa_Kerja"].describe().round(2).to_string())

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
rata = df.groupby("Departemen")["Gaji"].mean().reset_index()
sns.barplot(data=rata, x="Departemen", y="Gaji", ax=axes[0], hue="Departemen", legend=False)
axes[0].set_title("Rata-rata Gaji per Departemen")
axes[0].tick_params(axis="x", rotation=30)

sns.boxplot(data=df, x="Departemen", y="Gaji", ax=axes[1], hue="Departemen", legend=False)
axes[1].set_title("Distribusi Gaji per Departemen")
axes[1].tick_params(axis="x", rotation=30)

plt.tight_layout()
plt.savefig("analisis_karyawan.png", dpi=150)
print("\nVisualisasi disimpan ke analisis_karyawan.png")
