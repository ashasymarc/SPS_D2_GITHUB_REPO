# TAHAP 7 — Implementasi Python–Rust dan pengujian numerik

## Acuan modul
Mengikuti Modul SPS ITS 2026: Praktikum 1–3 (hlm. 149–151), status pengujian (hlm. 152), kontrak lintas bahasa (hlm. 153), rubrik (hlm. 154), persamaan (hlm. 155), dan panduan menjalankan ulang (hlm. 159).

## Kontrak numerik
- Data real menggunakan float64 / Rust f64.
- DFT forward memakai eksponen negatif dan tidak dinormalisasi.
- IDFT membagi hasil dengan N.
- Konvolusi menggunakan mode full dan zero extension; panjang keluaran N+M-1.
- FIR kausal menggunakan kondisi awal nol; keluaran sepanjang input.
- Perbandingan memakai `|y_R-y_P| <= atol + rtol*|y_P|`, bukan bitwise equality.
- Uji DFT dan Parseval dilakukan pada sinyal sintetis agar jawaban acuan diketahui.

## Menjalankan Python
Dari folder utama paket:
```bash
python -m pip install numpy
python -m unittest discover -s tests -v
```

## Menjalankan Rust (setelah Rust compiler tersedia)
Linux/macOS:
```bash
rustc --edition=2021 --test code/sps.rs -o sps_tests
./sps_tests
rustc --edition=2021 -O code/sps.rs -o sps_rust
./sps_rust
python code/verify_rust_output.py ./sps_rust
```
Windows PowerShell:
```powershell
rustc --edition=2021 --test code/sps.rs -o sps_tests.exe
.\sps_tests.exe
rustc --edition=2021 -O code/sps.rs -o sps_rust.exe
.\sps_rust.exe
python code/verify_rust_output.py .\sps_rust.exe
```

## Status aktual lingkungan saat paket dibuat
- Python: pengujian dapat dijalankan di lingkungan ini.
- Rust: `rustc` dan `cargo` tidak ditemukan. Karena itu source Rust dan 12 unit tests disediakan, tetapi kompilasi, eksekusi test Rust, dan verifikasi Rust–Python **belum dapat diklaim lulus**.
- Benchmark lintas bahasa belum dilakukan. Jangan menulis klaim Rust lebih cepat sebelum keduanya diukur pada mesin, input, compiler flags, dan kondisi yang sama.

## Batas dan interpretasi
Ini adalah implementasi referensi pedagogis untuk algoritma dasar. DFT langsung berkompleksitas O(N²), sesuai untuk uji kecil, bukan pengganti FFT untuk 2.220 sampel. Untuk FFT Rust, modul menyebut RustFFT 6.4.1; integrasi Cargo perlu dependency dan akses crate yang belum dilakukan di lingkungan ini.

## Berkas
- `code/sps_core.py`: referensi Python.
- `tests/test_sps.py`: 12 unit tests Python.
- `code/sps.rs`: implementasi Rust tanpa dependency, 12 unit tests, dan CLI demonstrasi.
- `code/verify_rust_output.py`: pembanding output CLI Rust dengan Python.
- `results/python_test_log.txt`: hasil eksekusi Python di lingkungan pembuatan paket.
