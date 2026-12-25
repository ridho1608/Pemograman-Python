"""Bersihkan CSV, lakukan analisis ringkas, dan hasilkan laporan visual."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _bersihkan_data(data: pd.DataFrame) -> tuple[pd.DataFrame, int, int, int, int]:
    if data.empty or len(data.columns) == 0:
        raise ValueError("CSV tidak berisi data dan kolom yang dapat dianalisis.")

    data = data.copy()
    data.columns = data.columns.astype(str).str.strip()
    if data.columns.duplicated().any() or any(not nama for nama in data.columns):
        raise ValueError("Nama kolom CSV harus terisi dan unik setelah spasi dibuang.")

    baris_awal = len(data)
    data = data.drop_duplicates().copy()
    duplikat_dihapus = baris_awal - len(data)

    for kolom in data.columns:
        if pd.api.types.is_object_dtype(data[kolom]) or pd.api.types.is_string_dtype(
            data[kolom]
        ):
            data[kolom] = data[kolom].astype("string").str.strip().replace("", pd.NA)
            if any(token in kolom.casefold() for token in ("tanggal", "date", "time")):
                tanggal = pd.to_datetime(
                    data[kolom], errors="coerce", format="mixed"
                )
                if tanggal.notna().any():
                    data[kolom] = tanggal
                    continue
            numerik = pd.to_numeric(data[kolom], errors="coerce")
            nilai_terisi = data[kolom].notna()
            if nilai_terisi.any() and numerik.loc[nilai_terisi].notna().all():
                data[kolom] = numerik

    missing_ditangani = int(data.isna().sum().sum())
    kolom_kosong = int(data.isna().all(axis=0).sum())
    data = data.dropna(axis=1, how="all")
    if data.empty or len(data.columns) == 0:
        raise ValueError("Semua kolom CSV kosong setelah pembersihan.")

    for kolom in data.columns:
        if pd.api.types.is_numeric_dtype(data[kolom]):
            data[kolom] = data[kolom].fillna(data[kolom].median())
        else:
            modus = data[kolom].mode(dropna=True)
            if modus.empty:
                data = data.drop(columns=kolom)
            else:
                data[kolom] = data[kolom].fillna(modus.iloc[0])

    data = data.dropna(axis=0, how="all")
    if data.empty or len(data.columns) == 0:
        raise ValueError("Tidak ada data valid setelah mengisi missing values.")
    return data, duplikat_dihapus, baris_awal, missing_ditangani, kolom_kosong


def generate_report(data_path: str | Path, output_dir: str | Path) -> str:
    """Buat heatmap, pairplot, bar agregasi, dan ringkasan teks dari CSV.

    Missing value numerik diisi median dan kategori diisi modus. Kolom tanggal
    dikenali dari nama yang memuat tanggal/date/time. Ringkasan dikembalikan
    sebagai string sekaligus ditulis ke summary.txt.
    """
    data_asli = pd.read_csv(data_path)
    (
        data,
        duplikat_dihapus,
        baris_awal,
        missing_ditangani,
        kolom_kosong,
    ) = _bersihkan_data(data_asli)
    numerik = data.select_dtypes(include="number")
    if numerik.empty:
        raise ValueError("Laporan memerlukan setidaknya satu kolom numerik.")

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    fig, ax = plt.subplots(figsize=(max(6, len(numerik.columns)), 5))
    sns.heatmap(numerik.corr(), annot=True, cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Heatmap Korelasi")
    fig.tight_layout()
    fig.savefig(folder / "heatmap_korelasi.png", dpi=150)
    plt.close(fig)

    kolom_pairplot = list(numerik.columns[:5])
    sampel = numerik[kolom_pairplot].sample(
        n=min(len(numerik), 1000), random_state=42
    )
    pair_grid = sns.pairplot(sampel, diag_kind="hist")
    pair_grid.fig.suptitle("Pairplot Kolom Numerik", y=1.02)
    pair_grid.fig.savefig(folder / "pairplot.png", dpi=150, bbox_inches="tight")
    plt.close(pair_grid.fig)

    kategorikal = data.select_dtypes(exclude="number").columns.tolist()
    fig, ax = plt.subplots(figsize=(10, 6))
    if kategorikal:
        kategori = kategorikal[0]
        nilai = numerik.columns[0]
        agregasi = data.groupby(kategori, dropna=False)[nilai].mean().sort_values(
            ascending=False
        ).head(15)
        sns.barplot(x=agregasi.values, y=agregasi.index.astype(str), ax=ax, color="teal")
        ax.set(title=f"Rata-rata {nilai} per {kategori}", xlabel=f"Rata-rata {nilai}", ylabel=kategori)
    else:
        agregasi = numerik.mean().sort_values(ascending=False)
        sns.barplot(x=agregasi.index, y=agregasi.values, ax=ax, color="teal")
        ax.set(title="Rata-rata Kolom Numerik", xlabel="Kolom", ylabel="Rata-rata")
        ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(folder / "bar_agregasi.png", dpi=150)
    plt.close(fig)

    ringkasan = [
        "RINGKASAN LAPORAN DATA",
        f"File sumber: {Path(data_path)}",
        f"Baris awal: {baris_awal}",
        f"Baris setelah duplikat dibuang: {len(data)}",
        f"Duplikat dihapus: {duplikat_dihapus}",
        f"Missing values ditangani: {missing_ditangani}",
        f"Kolom kosong dihapus: {kolom_kosong}",
        f"Jumlah kolom setelah pembersihan: {len(data.columns)}",
        f"Kolom numerik: {', '.join(numerik.columns)}",
        f"Rata-rata kolom numerik:\n{numerik.describe().loc[['mean']].to_string()}",
    ]
    korelasi = numerik.corr()
    if len(numerik.columns) > 1:
        pasangan = korelasi.where(
            ~pd.DataFrame(
                [[i == j for j in range(len(korelasi))] for i in range(len(korelasi))],
                index=korelasi.index,
                columns=korelasi.columns,
            )
        ).stack().dropna()
        if not pasangan.empty:
            pasangan_terkuat = pasangan.abs().idxmax()
            ringkasan.append(
                "Korelasi terkuat: "
                f"{pasangan_terkuat[0]} dan {pasangan_terkuat[1]} "
                f"({pasangan.loc[pasangan_terkuat]:.3f})"
            )
    teks = "\n".join(ringkasan)
    (folder / "summary.txt").write_text(teks + "\n", encoding="utf-8")
    data.to_csv(folder / "data_bersih.csv", index=False)
    return teks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_path", help="Path CSV yang akan dianalisis")
    parser.add_argument("output_dir", help="Folder untuk laporan dan hasil visual")
    args = parser.parse_args()
    try:
        ringkasan = generate_report(args.data_path, args.output_dir)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"Gagal membuat laporan: {error}", file=sys.stderr)
        return 1

    print(ringkasan)
    print(f"\nSeluruh keluaran disimpan ke: {Path(args.output_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
