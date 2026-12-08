# Sistem Pengolahan Sinyal (SPS) — Studi Kasus D2

CRAFFTY HANA MARSHALLYA CHANDRA (2042251054)
Mata Kuliah: Sistem Pengolahan Sinyal
Departemen: Teknik Instrumentasi
Fakultas: Fakultas Vokasi
Institusi: Institut Teknologi Sepuluh Nopember
Tahun Akademik: 2026

Repositori ini mendokumentasikan pipeline analisis data *electronic nose* pada 12 potongan daging sapi. Proyek mencakup audit data, preprocessing, FIR/konvolusi, perbandingan filter, DFT/FFT, implementasi Python–Rust, laporan LaTeX, dan dashboard Streamlit.

## Isi repositori

| Folder | Isi |
|---|---|
| `report/` | Sumber laporan LaTeX (`.tex`), PDF hasil kompilasi, gambar, dan petunjuk kompilasi |
| `data/processed/` | 12 CSV data potongan daging beserta metadata |
| `analysis_pipeline/01_audit/` | Audit struktur dan inventaris sumber |
| `analysis_pipeline/02_preprocessing/` | Skrip preprocessing dan hasil olahan |
| `analysis_pipeline/03_fft/` | Ringkasan FFT dan grafik untuk 12 potongan |
| `analysis_pipeline/04_fir_convolution/` | Hasil FIR kausal, metrik, dan validasi |
| `analysis_pipeline/05_filter_comparison/` | Perbandingan metode filtering dan grafik |
| `analysis_pipeline/06_dft_fft/` | DFT/FFT, Parseval, dan ringkasan spektral |
| `analysis_pipeline/07_python_rust/` | Implementasi Python, Rust, unit test, dan log uji |
| `dashboard/` | Aplikasi Streamlit, dependensi, data input, hasil, dan panduan |
| `results/` | Ringkasan metrik dan gambar pilihan |
| `docs/` | Catatan penggunaan dan status reproduksibilitas |

## Dataset

Data yang digunakan terdiri dari 12 potongan daging sapi. Setiap CSV berisi 2.220 sampel dan 11 kanal sensor. Kolom `Minute` merepresentasikan interval pengambilan sampel satu menit. Satuan fisik pembacaan sensor perlu ditelusuri pada dokumentasi instrumen; repositori ini mempertahankan nilai sebagaimana tersedia di berkas sumber.

## Menjalankan dashboard

Persyaratan: Python 3.10 atau lebih baru.

```bash
cd dashboard
python -m venv .venv
```

Aktifkan virtual environment:

Windows:
```powershell
.venv\\Scripts\\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Instal dependensi dan jalankan:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Dashboard akan terbuka di browser pada alamat lokal yang ditampilkan terminal.

## Kompilasi laporan LaTeX

```bash
cd report
pdflatex -interaction=nonstopmode Laporan_Analisis_SPS_D2.tex
pdflatex -interaction=nonstopmode Laporan_Analisis_SPS_D2.tex
```

## Pengujian Python

Dari folder root repositori, jalankan:
```bash
python -m unittest discover -s analysis_pipeline/07_python_rust/tests -v
```

Implementasi Rust disertakan sebagai sumber. Kompilasi dan pengujian Rust harus dijalankan pada mesin yang memiliki `rustc`/Cargo sebelum menyatakan validasi Rust lulus.

## Catatan reproduksibilitas

- Hasil dashboard memiliki catatan smoke test, tetapi tetap perlu diuji lokal di browser.
- Rumus operasional metrik `roughness` perlu ditelusuri dan dicatat di skrip sumber.
- Batas numerik pita Low/Mid/High perlu didokumentasikan dari kode pembentuk metrik.
- SNR proxy bukan SNR fisik terukur karena tidak tersedia sinyal referensi bersih.

## Struktur tahap

Urutan kerja proyek ditata dari audit hingga implementasi:
1. Audit sumber.
2. Preprocessing.
3. Analisis FFT awal.
4. Konvolusi FIR.
5. Perbandingan filtering.
6. DFT/FFT dan validasi Parseval.
7. Implementasi Python–Rust dan pengujian.
