# Laporan LaTeX

File utama: `Laporan_Analisis_SPS_D2.tex`.

## Kompilasi
Jalankan dua kali agar daftar isi dan referensi halaman diperbarui:

```bash
pdflatex -interaction=nonstopmode Laporan_Analisis_SPS_D2.tex
pdflatex -interaction=nonstopmode Laporan_Analisis_SPS_D2.tex
```

Kompilasi memerlukan distribusi LaTeX dengan paket `geometry`, `babel`, `amsmath`, `graphicx`, `booktabs`, `float`, `enumitem`, `xcolor`, `fancyhdr`, `titlesec`, dan `caption`.

Semua gambar yang dipanggil oleh file `.tex` disimpan di folder `figures/`; nama path gambar pada sumber LaTeX perlu diarahkan ke `figures/` ketika mengompilasi dari direktori ini.
