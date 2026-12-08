TAHAP 3 - ANALISIS FFT SELURUH DATA BEEF CUTS

Cakupan:
- 12 jenis potongan daging
- 11 kanal sensor per potongan
- 2.220 sampel per kanal
- 132 deret sinyal mentah
- 4 kondisi spektrum per deret: Raw, MA15, MA61, Gaussian sigma 10
- Total 528 spektrum dianalisis

Pra-pemrosesan FFT:
1. Interval waktu diambil dari kolom Minute (1 menit).
2. Tren linear dihilangkan dari setiap deret.
3. Hann window diterapkan.
4. Spektrum satu sisi dihitung menggunakan real FFT (rFFT).
5. Komponen DC tidak disertakan dalam perhitungan fitur spektral.

Parameter sampling:
- Sampling interval: 1 menit/sampel
- Sampling frequency: 1 sampel/menit
- Nyquist: 0,5 cycles/minute
- Resolusi frekuensi: 1/(2220 menit) = 0,00045045 cycles/minute

Definisi fitur:
- Peak frequency: frekuensi non-DC dengan amplitudo spektrum terbesar.
- Spectral centroid: rata-rata frekuensi berbobot kuadrat amplitudo spektrum.
- Low/mid/high band fraction: proporsi kuadrat amplitudo pada masing-masing sepertiga rentang frekuensi non-DC sampai Nyquist.

Temuan agregat:
- Raw memiliki rata-rata proporsi daya pita atas sekitar 0,029329.
- MA15 mengurangi proporsi pita atas sekitar 99,58% terhadap raw.
- MA61 mengurangi proporsi pita atas sekitar 99,97% terhadap raw.
- Gaussian sigma 10 mengurangi proporsi pita atas mendekati 100% pada pembagian pita yang digunakan.
- Kanal MQ8 dan MQ9 memiliki centroid spektral rata-rata tertinggi pada data mentah; MQ137 dan MQ138 termasuk yang terendah.

Interpretasi dan batasan:
- Hasil menunjukkan filtering menekan komponen frekuensi lebih tinggi secara kuat. Itu belum membuktikan bahwa semua komponen yang ditekan adalah noise.
- Data memiliki tren lambat dan transien; perubahan tersebut dapat membawa informasi pengukuran.
- Puncak FFT adalah fitur temporal, bukan identifikasi senyawa kimia.
- Label kelas dan satuan fisik sensor tidak ditafsirkan dari FFT.
- Tidak tersedia sinyal referensi bersih untuk menghitung SNR sebenarnya.
- Proporsi pita dihitung dengan pembagian rentang frekuensi menjadi tiga bagian sama besar; ini adalah ringkasan deskriptif, bukan batas frekuensi biologis/kimia yang tervalidasi.

File:
- FFT_All_12_Cuts_11_Sensors_Raw_vs_Filters.xlsx / .csv: metrik 528 spektrum.
- FFT_Raw_Summary_By_Sensor.csv: ringkasan spektrum raw per sensor.
- FFT_HighBand_Power_Comparison.png: perbandingan proporsi pita atas.
- FFT_Raw_Spectral_Centroid_By_Sensor.png: centroid spektral raw per sensor.
- plots/: 12 grafik, satu per potongan daging, berisi 11 kanal.
