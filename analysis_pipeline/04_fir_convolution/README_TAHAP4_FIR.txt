TAHAP 4 - KONVOLUSI DAN FIR

Data: 12 Beef Cuts x 11 kanal = 132 deret; masing-masing 2.220 sampel, interval 1 menit.

Kernel FIR moving average 15 tap:
h[k] = 1/15 untuk k=0,...,14; selain itu 0.
Jumlah koefisien (DC gain) = 1.
Group delay untuk kernel simetris = (15-1)/2 = 7 sampel = 7 menit.

Keluaran utama:
- FIR kausal, keadaan awal nol, dihitung dengan lfilter.
- Implementasi streaming memproses blok 137 sampel dan membawa state 14 sampel sebelumnya.
- Keluaran streaming dibandingkan dengan lfilter.
- Keluaran kausal sama dengan 15 sampel pertama dari konvolusi full.
- Untuk visualisasi yang disejajarkan terhadap waktu input, kompensasi delay 7 sampel dilakukan dan 7 sampel awal serta 7 sampel akhir tidak ditampilkan karena efek batas/keadaan awal.

Validasi:
- Contoh manual modul: x=[1,2,3], h=[1,-1,2], hasil y=[1,1,3,1,6].
- Galat maksimum lfilter vs streaming: 0.
- Galat maksimum lfilter vs prefix full convolution: 0.
- Perbedaan interior FIR15 terkompensasi vs centered MA15: 0.

Catatan interpretasi:
FIR15 adalah filter low-pass moving average. Penghalusan dapat mengurangi fluktuasi cepat, tetapi juga mengubah transien. Sinyal awal pada keluaran kausal zero-state mengalami transien awal karena sampel sebelum awal rekaman dianggap nol. Hasil tepi tidak boleh dicampur tanpa menyebut asumsi batas.
