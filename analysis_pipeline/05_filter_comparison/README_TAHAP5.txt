TAHAP 5 - PERBANDINGAN FILTER

Dataset: 12 beef cuts x 11 kanal = 132 kanal; 2.220 sampel per kanal; interval 1 menit.
Metode:
1. MA15 centered, window 15.
2. MA61 centered, window 61.
3. Gaussian sigma=10 sampel, truncate=4 sigma, boundary mode reflect.
4. FIR15 kausal, lalu dikompensasi group delay 7 sampel untuk perbandingan offline.

Semua metrik dibandingkan pada common interior n=40 sampai N-41 agar dukungan tepi setara.
Roughness = simpangan baku beda-sampel pertama.
Roughness ratio = roughness filtered / roughness raw.
Residual RMS = RMS(raw - filtered), bukan noise murni.
RMS change = perubahan RMS keluaran terhadap raw.

PENTING:
Tidak tersedia pasangan sinyal benar dan noise terpisah pada dataset. Karena itu residual RMS tidak boleh disebut noise murni, dan tidak boleh mengklaim SNR meningkat. Roughness lebih rendah menunjukkan keluaran lebih halus, tetapi bisa juga berarti transien dan perubahan sinyal ikut teredam.
Centered MA dan Gaussian menggunakan sampel masa depan sehingga cocok untuk analisis offline, bukan keluaran real-time tanpa buffering. FIR kausal memiliki delay kelompok 7 sampel untuk 15 tap.
Frekuensi sampling D2 = 1/60 Hz; Nyquist = 1/120 Hz = 0.0083333 Hz. Resolusi DFT untuk 2220 sampel = 1/2220 cycles/min = 7.5075e-6 Hz.
