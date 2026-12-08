TAHAP 6 - DFT, FFT, DAN VALIDASI SPEKTRUM D2

Cakupan:
- 12 beef cuts x 11 kanal = 132 sinyal raw.
- 2.220 sampel per sinyal.
- Empat kondisi spektrum: Raw, MA15, MA61, Gaussian sigma 10.
- Total 528 spektrum.

Audit waktu:
- Minute bertambah 1 menit secara konsisten pada setiap lembar.
- Ts = 1 min/sampel; fs = 1 sampel/min = 0.016666666667 Hz.
- Nyquist = 0.5 cycles/min = 0.008333333333 Hz.
- Resolusi DFT = 1/2220 = 0.000450450450 cycles/min = 7.507507507508e-06 Hz.
- Span waktu antarujung = 2219 min; interval DFT = 2220 min.
- Lembar diproses terpisah, tidak digabung.

Konvensi DFT:
X[k] = sum(n=0..N-1) x[n] exp(-j 2 pi k n/N)
x[n] = (1/N) sum(k=0..N-1) X[k] exp(j 2 pi k n/N)
Parseval: sum |x[n]|^2 = (1/N) sum |X[k]|^2.

Pipeline spektrum:
- Linear detrend, lalu Hann periodic.
- rFFT, frekuensi dalam cycles/minute.
- Amplitudo satu sisi dibagi sum(window); bin positif dikali 2, DC dan Nyquist tidak.
- DC dikeluarkan dari penentuan peak dan spectral centroid.
- PSD dihitung dengan normalisasi density; satuan file-unit^2 per cycles/minute.
- Low/mid/high band: tiga bagian sama pada rentang non-DC sampai Nyquist, hanya ringkasan deskriptif.

Validasi:
- DFT langsung vs NumPy FFT pada sinyal sintetis N=64.
- FFT-IFFT roundtrip.
- Parseval untuk 132 sinyal raw tanpa window.
- Jangan menganggap error kecil numerik sebagai bukti validitas fisik sensor.

Batas interpretasi:
- Puncak spektral adalah pola basis temporal pada rekaman terbatas, bukan identifikasi senyawa.
- Detrend mengubah pertanyaan: spektrum merepresentasikan variasi di sekitar tren.
- Hann mengurangi sidelobe leakage tetapi memperlebar mainlobe.
- Zero padding hanya merapatkan grid, tidak menambah informasi.
- Filtering menekan pita tertentu tetapi tidak membuktikan komponen tersebut noise.
- Tidak ada sinyal referensi bersih untuk SNR sebenarnya.
