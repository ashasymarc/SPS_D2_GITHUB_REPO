# Tahap 2 - Python Preprocessing: Beef Cuts

## Tujuan
Menyiapkan dataset e-nose Beef Cuts menjadi tabel numerik terstruktur yang konsisten untuk analisis sinyal berikutnya. Tahap ini hanya melakukan pembacaan, validasi tipe data, penambahan indeks sampel, dan ekspor. Filtering sengaja belum dilakukan agar sinyal mentah tetap tersedia sebagai pembanding eksperimen DSP.

## Sumber dan struktur
Workbook: `Datasets/Dataset for electronic nose from various beef cuts/e-nose_dataset_12_beef_cuts.xlsx`

Workbook memiliki 12 sheet:
- Inside-Outside
- Round
- Top Sirloin
- Tenderloin
- Flap meat
- Striploin
- Rib eye
- Skirt meat
- Brisket
- Clod Chuck
- Shin
- Fat

Setiap sheet memiliki 2.220 baris data (di luar baris header) dan 14 kolom asli: `Minute`, `TVC`, `Label`, serta 11 kanal sensor (`MQ135`, `MQ136`, `MQ137`, `MQ138`, `MQ2`, `MQ3`, `MQ4`, `MQ5`, `MQ6`, `MQ8`, `MQ9`).

## Hasil preprocessing
- Total rekaman: 26,640
- Total kolom setelah penambahan indeks: 16
- Kanal sensor: 11
- Rentang Minute: 1 sampai 2220
- Interval Minute median: 1 menit
- Missing value setelah konversi numerik: 0
- Duplikasi baris penuh: 0
- Nilai Label ditemukan: [1, 2, 3, 4]

## Distribusi Label
|   Label |   jumlah_sampel |   TVC_min |   TVC_maks |   TVC_rata2 |
|--------:|----------------:|----------:|-----------:|------------:|
|       1 |            3540 |   1.87589 |    2.95438 |     2.40925 |
|       2 |            4140 |   3.03398 |    3.99976 |     3.69865 |
|       3 |            3120 |   4.02648 |    4.94293 |     4.31796 |
|       4 |           15840 |   5.00361 |    5.75803 |     5.42835 |

Label 1-4 dipertahankan sebagaimana tersimpan pada sumber. Makna semantik setiap label harus dikonfirmasi dari dokumentasi dataset sebelum diberi nama kelas. Nilai TVC dipertahankan sebagai variabel numerik terpisah.

## Keputusan pembersihan
1. Nama kolom dirapikan dengan menghapus spasi berlebih.
2. Kolom numerik dikonversi ke tipe numerik.
3. Nama potongan daging ditambahkan sebagai kolom `Cut`.
4. `Sample_Index` ditambahkan mulai dari 0 untuk setiap potongan daging.
5. Data digabungkan menjadi satu CSV panjang dan juga diekspor per potongan.
6. Tidak dilakukan interpolasi, normalisasi, penghapusan outlier, maupun filtering.

## Alasan interval sampling
Kolom `Minute` bertambah satu pada setiap baris, sehingga interval nominal yang terlihat pada workbook adalah satu menit. Dengan asumsi setiap baris memang merepresentasikan satu menit waktu nyata, frekuensi sampling nominal adalah 1/60 Hz (sekitar 0,01667 sampel per detik). Jika analisis hanya menggunakan indeks sampel, spektrum harus dilaporkan dalam siklus/sampel, bukan Hz.

## Rekomendasi eksperimen DSP berikutnya
- Gunakan satu kanal sensor dahulu, misalnya MQ135, sebagai contoh alur.
- Terapkan moving-average FIR dengan panjang jendela eksplisit (misalnya N=5) sebagai baseline.
- Bandingkan sinyal mentah dan hasil filter pada domain waktu.
- Hitung FFT pada sinyal mentah dan sinyal terfilter untuk melihat perubahan spektrum.
- Uji implementasi yang sama pada Rust dan bandingkan kesalahan numerik serta waktu eksekusi.
- Jangan mencampur rekaman antar-potongan daging saat melakukan filtering.

## Batasan
- Satuan dan interpretasi fisik nilai kanal MQ tidak disimpulkan hanya dari nama kolom.
- Arti Label 1-4 belum diberi nama kelas tanpa dokumentasi pendukung.
- Interval satu menit disimpulkan dari kolom `Minute`; verifikasi dokumentasi akuisisi diperlukan sebelum menyebutnya sampling rate perangkat yang terkalibrasi.
