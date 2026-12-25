"""Praktik 1: Simulasi 10.000 nilai ujian (NumPy) + histogram (Matplotlib)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

np.random.seed(42)  # agar hasil dapat direproduksi
nilai = np.random.normal(loc=75, scale=10, size=10_000)
nilai = np.clip(nilai, 0, 100)  # nilai ujian dibatasi 0-100

kategori = {
    "A (>85)": np.sum(nilai > 85),
    "B (70-85)": np.sum((nilai >= 70) & (nilai <= 85)),
    "C (55-70)": np.sum((nilai >= 55) & (nilai < 70)),
    "D (<55)": np.sum(nilai < 55),
}

print(f"Rata-rata nilai : {nilai.mean():.2f}")
print(f"Standar deviasi : {nilai.std():.2f}")
print("\nDistribusi kategori nilai:")
for nama, jumlah in kategori.items():
    print(f"  {nama:<10} : {jumlah:>6} mahasiswa ({jumlah / len(nilai) * 100:.2f}%)")

plt.figure(figsize=(9, 5))
plt.hist(nilai, bins=30, color="#2E86AB", edgecolor="white")
for batas, warna in [(55, "red"), (70, "orange"), (85, "green")]:
    plt.axvline(batas, color=warna, linestyle="--", label=f"Batas {batas}")
plt.title("Distribusi 10.000 Nilai Ujian (Mean=75, Std=10)")
plt.xlabel("Nilai")
plt.ylabel("Frekuensi")
plt.legend()
plt.tight_layout()
plt.savefig("histogram_nilai.png", dpi=150)
print("\nHistogram disimpan ke histogram_nilai.png")
