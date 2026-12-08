# SPS Analysis Dashboard

Dashboard interaktif untuk project Sistem Pengolahan Sinyal (SPS), studi kasus electronic nose pada 12 beef cuts.

## Isi
- `app.py`: aplikasi Streamlit.
- `input/`: 12 CSV data mentah, README, dan metadata.
- `results/`: tabel metrik filtering, FFT, perbandingan filter, dan DFT/FFT.

## Menjalankan di Windows
1. Ekstrak folder project.
2. Buka Command Prompt / PowerShell pada folder `SPS_ANALYSIS_DASHBOARD`.
3. Buat virtual environment (opsional tetapi disarankan):
   `python -m venv .venv`
4. Aktifkan:
   `.venv\\Scripts\\activate`
5. Install:
   `pip install -r requirements.txt`
6. Jalankan:
   `streamlit run app.py`

Browser akan membuka dashboard secara lokal.

## Menu
1. Overview
2. Signal Explorer
3. Filtering Analysis
4. FFT Analysis
5. Sensor & Cut Comparison
6. Dataset & Export

## Catatan metodologis
- Setiap beef cut berisi 2.220 sampel dan 11 kanal sensor.
- Interval sampling 1 menit (60 detik), sehingga frekuensi sampling 1 sampel/menit dan Nyquist 0,5 cycles/minute.
- Filter yang disediakan: moving average 15 titik (MA15), moving average 61 titik (MA61), dan Gaussian sigma 10 sampel (radius 40).
- Ekstensi tepi konvolusi untuk filter interaktif menggunakan odd-symmetric extension.
- FFT interaktif menggunakan linear detrending, periodic Hann window, dan one-sided real FFT.
- SNR proxy dihitung sebagai 10 log10(sum(filtered^2) / sum((raw-filtered)^2)). Ini bukan SNR fisik terukur karena tidak tersedia clean reference signal.
- Puncak spektrum merupakan fitur temporal dan tidak dapat langsung ditafsirkan sebagai identifikasi senyawa kimia.
- Dashboard tidak mengubah CSV sumber.
