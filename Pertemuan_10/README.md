# Pertemuan 10 - Analisis Data dengan Python

## Persiapan

Instal pustaka yang digunakan:

```powershell
python -m pip install -r Pertemuan_10\requirements.txt
```

Jalankan perintah dari root proyek. Grafik dan CSV hasil program disimpan di
folder `Pertemuan_10`, kecuali laporan nomor 6 yang mengikuti `output_dir`.

## Program

1. `01_simulasi_nilai_ujian.py` mensimulasikan 10.000 nilai dengan seed tetap,
   menghitung persentase A (>85), B (70 sampai 85), C (55 sampai <70), dan D
   (<55), lalu menyimpan histogram.
2. `02_analisis_karyawan.py` membuat data sintetis 50 karyawan, menganalisis
   gaji dan masa kerja, serta menyimpan CSV dan grafik bar/box plot.
3. `03_analisis_penjualan.py <csv_path>` membaca CSV dengan kolom
   `Tanggal`, `Kategori_Produk`, dan `Pendapatan`. Baris duplikat, nilai
   kosong, tanggal tidak valid, dan pendapatan nonnumerik dibersihkan.
4. `04_analisis_ipk_mahasiswa.py <data_mahasiswa.csv> <data_nilai.csv>`
   mengharuskan kolom `NIM,Nama,Prodi` dan `NIM,Kode_MK,Nilai`. `Nilai`
   diasumsikan berupa bobot numerik skala 0-4; IPK adalah rata-rata sederhana
   antar mata kuliah yang memiliki nilai valid.
5. `05_analisis_time_series.py <csv_path>` membaca kolom
   `Tanggal`, `Jumlah_Transaksi`, dan `Total_Nilai`. Data dijumlahkan per hari,
   minggu, dan bulan. Hari tanpa transaksi dianggap bernilai nol. Grafik
   menampilkan moving average tujuh hari dan pendekatan confidence interval
   95% untuk rata-rata rolling tersebut.
6. `06_generate_report.py <data_path> <output_dir>` membersihkan CSV, mengisi
   nilai numerik yang kosong dengan median dan kategori dengan modus, lalu
   membuat heatmap korelasi, pairplot, bar plot agregasi, CSV bersih, serta
   ringkasan teks.

Contoh:

```powershell
python Pertemuan_10\01_simulasi_nilai_ujian.py
python Pertemuan_10\03_analisis_penjualan.py Pertemuan_10\data_penjualan.csv
python Pertemuan_10\04_analisis_ipk_mahasiswa.py Pertemuan_10\data_mahasiswa.csv Pertemuan_10\data_nilai.csv
python Pertemuan_10\05_analisis_time_series.py Pertemuan_10\data_transaksi_harian.csv
python Pertemuan_10\06_generate_report.py Pertemuan_10\data.csv Pertemuan_10\laporan
```
