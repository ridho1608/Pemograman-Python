"""Simulasikan nilai ujian normal dan tampilkan persentase tiap kategori."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    rng = np.random.default_rng(42)
    nilai = rng.normal(loc=75, scale=10, size=10_000)
    kategori = np.select(
        [nilai > 85, nilai >= 70, nilai >= 55],
        ["A", "B", "C"],
        default="D",
    )

    print("Persentase nilai ujian:")
    for huruf in ("A", "B", "C", "D"):
        jumlah = int(np.count_nonzero(kategori == huruf))
        print(f"  {huruf}: {jumlah / nilai.size:.2%} ({jumlah} mahasiswa)")

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(nilai, bins=30, color="steelblue", edgecolor="white")
    ax.set(
        title="Distribusi 10.000 Nilai Ujian (Normal: mean=75, std=10)",
        xlabel="Nilai",
        ylabel="Jumlah mahasiswa",
    )
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    output = Path(__file__).with_name("distribusi_nilai_ujian.png")
    fig.savefig(output, dpi=150)
    plt.close(fig)
    print(f"Histogram disimpan ke: {output}")


if __name__ == "__main__":
    main()
