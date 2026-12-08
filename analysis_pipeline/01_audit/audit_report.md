# Laporan Audit Dataset Sistem Pengolahan Sinyal

## 1. Tujuan
Audit dilakukan untuk memahami struktur arsip mentah sebelum preprocessing. Tahap ini hanya membaca dan memeriksa metadata/struktur data; tidak ada sampel yang dihapus, diubah, dihaluskan, atau dinormalisasi.

## 2. Ringkasan arsip
- Arsip sumber: `Datasets.zip`
- Jumlah seluruh berkas di dalam ZIP: 1.335
- Ukuran total tidak terkompresi: sekitar 336,58 MB
- Kelompok dataset: 8
- Berkas samping macOS (`__MACOSX` dan `._*`) bukan rekaman sinyal dan harus dikecualikan dari pemrosesan.

## 3. Inventaris delapan dataset

| No. | Dataset | Format utama | Struktur yang ditemukan | Catatan awal |
|---:|---|---|---|---|
| 1 | Calibration chemicals | TXT | 418 rekaman TXT di `data/dataset`, ditambah `readme.txt`; contoh rekaman memiliki 1.454 baris × 56 kolom teks/angka | Data mengandung timestamp, metadata lingkungan, kanal sensor, teks Mandarin, nilai nol/negatif, dan kemungkinan dropout/saturasi. Modul menyebut 39 kanal gas + 7 kanal lingkungan. |
| 2 | Beef cuts | XLSX | 12 sheet potongan daging; masing-masing 2.220 baris data × 14 kolom termasuk header | Kolom: Minute, TVC, Label, dan 11 kanal MOS (MQ). Interval waktu tercatat 1 menit per sampel pada modul. |
| 3 | Mixed explosives | HDF5 + TXT | Array `dataset_1` berbentuk (420, 7, 300); file label berisi 420 label | 6 kanal MOX + suhu menurut modul; 300 sampel per rekaman. Label: `Explosives` dan `No_explosives`. Perlu memetakan dimensi array ke rekaman/kanal/sampel. |
| 4 | Fruits and vegetables | CSV | 40 CSV: 10 komoditas × 4 sensor; total 18.174 baris pengukuran non-header pada file CSV | Kolom mentah: id, value, feed_id, created_at, label. Kolom `value` menggabungkan ID sampel dan nilai sensor, sehingga perlu diurai. Label kematangan tidak seragam dan ada label kosong. Sampling gas dan NIR tidak seragam. |
| 5 | Vapor recognition / polymer vapour array | XLSX | Sheet `Raw Data`, 3.802 baris × 56 kolom; 8 grup IDA × 7 sensor | Modul mengidentifikasi 56 kanal komposit polimer-karbon (8 IDA × 7) dan satu rekaman dengan sekitar 3.800 sampel. Struktur header bertingkat perlu dipertahankan saat parsing. |
| 6 | NH3/H2 mixture | CSV | 52.535 baris data × 13 kolom (10 fitur + Gas A + Gas B + Label), setara 35 campuran × 1.501 sampel | Data numerik multikanal. Modul menjelaskan satu pulsa per campuran; konsentrasi gas perlu dipertahankan sebagai target/metadata, bukan dianggap kanal waktu. |
| 7 | Staircase thermal modulation | XLSX | `data.xlsx`: 99 × 450; `label.xlsx`: 99 × 1 | 450 nilai mewakili 30 sensor × 15 tingkat tegangan pemanas menurut modul. Label harus disejajarkan berdasarkan urutan 99 baris. Sumbu utamanya adalah tingkat tegangan, bukan waktu biasa. |
| 8 | Pork adulteration | CSV | 420 CSV rekaman aktual; masing-masing memiliki 10 kolom numerik tanpa header. Arsip juga memuat 420 file samping macOS `._*` | Nama rekaman memuat komposisi S000, S010, S025, S050, S075, S090, S100. Pemeriksaan mentah menemukan 300 file berisi 60 baris dan 120 file berisi 120 baris; hal ini harus direkonsiliasi dengan keterangan modul (N median 60, Ts=2 s) sebelum FFT atau penyamaan panjang. |

## 4. Temuan penting untuk rancangan preprocessing

### 4.1 Data tidak boleh diperlakukan dengan satu parser
Arsip mencampur TXT berkolom spasi, CSV biasa, CSV dengan nilai gabungan `unit:nilai`, XLSX dengan beberapa sheet atau header bertingkat, serta HDF5 dengan array tiga dimensi. Setiap dataset memerlukan loader tersendiri sebelum diekspor ke format terpadu.

### 4.2 Label dan metadata harus dipisahkan dari sinyal
Kolom `Label`, `TVC`, `Gas A`, `Gas B`, nama komoditas, komposisi campuran, timestamp, dan ID rekaman tidak otomatis merupakan kanal sinyal. Data tersebut harus disimpan sebagai metadata/target agar tidak ikut difilter atau dimasukkan ke FFT secara keliru.

### 4.3 Sampling rate tidak boleh ditebak
Modul menyebutkan beberapa karakteristik sampling: beef 60 s, pork 2 s, mixed explosives 1 s, polymer array 30 s, calibration 1 s. Untuk buah/sayur sampling tidak seragam; NH3/H2 dan staircase memiliki sumbu pengukuran khusus. Nilai `fs` hanya boleh dipakai jika didukung metadata atau dokumentasi dataset.

### 4.4 Anomali tidak otomatis dihapus
Nilai nol, negatif, konstan, atau ekstrem dapat merupakan karakteristik sensor atau kode dropout/saturasi. Audit berikutnya harus menandai anomali dan menyimpan alasan; penghapusan/interpolasi baru diputuskan setelah pemeriksaan per kanal dan berdasarkan materi modul.

### 4.5 Perbedaan yang perlu diverifikasi
- Modul merangkum pork dengan median panjang rekaman 60 sampel, tetapi 120 dari 420 CSV mentah memiliki 120 baris. Perlu dilihat apakah loader modul memang memangkas/menangani rekaman tersebut atau apakah ada perbedaan versi data.
- Modul menyebut 418 rekaman calibration; arsip berisi 418 TXT rekaman di folder data ditambah satu `readme.txt`.
- Pada fruit, label memiliki variasi kapitalisasi (`Fresh`/`Intermediate fresh`/`Intermediate Fresh`) dan sebagian nilai label kosong. Jangan menyatukan label sebelum memeriksa definisi kelas aslinya.

## 5. Rekomendasi tahapan selanjutnya
1. Buat loader khusus untuk setiap format mentah.
2. Bentuk skema rekaman terpadu: `dataset`, `record_id`, `time_s` atau `sample_index`, `channel`, `value`, `label`, `metadata`, dan `fs` jika diketahui.
3. Validasi jumlah rekaman dan label terhadap dokumentasi.
4. Tandai missing value, nilai konstan, dropout, saturasi, duplikasi, dan interval sampling tidak seragam.
5. Ekspor CSV/JSON bersih tanpa mengubah data mentah; catat setiap transformasi di log.
6. Setelah struktur sinyal valid, pilih konvolusi/filter/DFT/FFT yang sesuai dengan karakteristik masing-masing dataset.

## 6. Catatan perangkat keras
Pengguna belum memiliki board ESP32-S3 fisik. Karena itu, tahap Rust dapat dikerjakan dan diuji pada komputer terlebih dahulu. Pengujian flashing, waktu eksekusi pada chip, penggunaan RAM/flash perangkat, dan validasi I/O ESP32-S3 tidak boleh diklaim selesai tanpa board. Kita tetap dapat menyiapkan kode Rust portabel dan, bila diperlukan, memeriksa kompilasi target embedded secara terpisah.

## 7. Artefak audit
- `audit_dataset.py`: skrip audit read-only.
- `file_inventory.csv`: inventaris file data.
- `workbook_sheets.csv`: dimensi dan nama sheet workbook.
- `hdf5_structure.csv`: key, bentuk array, dan tipe data HDF5.
- `audit_summary.json`: ringkasan mesin-baca.
