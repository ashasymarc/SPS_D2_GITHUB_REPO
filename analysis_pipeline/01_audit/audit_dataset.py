#!/usr/bin/env python3
"""Audit arsip dataset SPS e-nose tanpa mengubah data mentah."""
from pathlib import Path
import zipfile, csv, json, os, re, io, statistics, collections
from datetime import datetime

ZIP_PATH = Path(__file__).resolve().parents[2] / 'Datasets.zip'
OUT = Path(__file__).resolve().parent
DATA_EXT = {'.csv', '.txt', '.xlsx', '.xls', '.h5', '.hdf5'}

def safe_decode(b):
    for enc in ('utf-8-sig', 'utf-8', 'gb18030', 'latin1'):
        try: return b.decode(enc)
        except UnicodeDecodeError: pass
    return b.decode('utf-8', errors='replace')

def text_shape(zf, info, limit=200000):
    raw = zf.read(info)[:limit]
    text = safe_decode(raw)
    lines = [x for x in text.splitlines() if x.strip()]
    if not lines: return {'rows_sampled': 0, 'columns_sampled': None, 'delimiter': None, 'first_line': ''}
    first = lines[0]
    if info.filename.lower().endswith('.csv'):
        try:
            dialect = csv.Sniffer().sniff('\n'.join(lines[:10]), delimiters=',;\t ')
            delim = dialect.delimiter
        except Exception: delim = ','
    else: delim = None
    if delim:
        try: cols = len(next(csv.reader([first], delimiter=delim)))
        except Exception: cols = None
    else:
        cols = len(first.split())
    return {'rows_sampled': len(lines), 'columns_sampled': cols, 'delimiter': delim or 'whitespace', 'first_line': first[:240]}

def main():
    if not ZIP_PATH.exists():
        raise FileNotFoundError(f'ZIP tidak ditemukan: {ZIP_PATH}')
    zf = zipfile.ZipFile(ZIP_PATH)
    files = [i for i in zf.infolist() if not i.is_dir()]
    datasets = collections.defaultdict(list)
    for info in files:
        parts = info.filename.split('/')
        if len(parts) > 2 and parts[0] == 'Datasets':
            datasets[parts[1]].append(info)

    records = []
    workbook_details = []
    hdf_details = []
    for dataset, items in datasets.items():
        data_items = [i for i in items if Path(i.filename).suffix.lower() in DATA_EXT and '__MACOSX' not in i.filename and '/._' not in i.filename]
        for info in data_items:
            ext = Path(info.filename).suffix.lower()
            row = {'dataset': dataset, 'file': info.filename, 'extension': ext, 'size_bytes': info.file_size,
                   'rows_sampled': None, 'columns_sampled': None, 'delimiter': None, 'notes': ''}
            if ext in {'.csv', '.txt'}:
                s = text_shape(zf, info)
                row.update({k:s[k] for k in ('rows_sampled','columns_sampled','delimiter')})
                if ext == '.txt' and any(ord(c)>127 for c in s['first_line']): row['notes'] = 'Terdapat karakter non-ASCII/metadata teks; jangan parsing sebagai angka mentah tanpa aturan.'
            elif ext == '.xlsx':
                try:
                    import openpyxl
                    wb = openpyxl.load_workbook(io.BytesIO(zf.read(info)), read_only=True, data_only=True)
                    for ws in wb.worksheets:
                        workbook_details.append({'dataset':dataset,'file':info.filename,'sheet':ws.title,'rows':ws.max_row,'columns':ws.max_column})
                    row['notes'] = 'Workbook; detail sheet tersedia di workbook_sheets.csv.'
                    wb.close()
                except Exception as e: row['notes'] = f'Gagal membaca workbook: {e}'
            elif ext in {'.h5','.hdf5'}:
                try:
                    import h5py
                    with h5py.File(io.BytesIO(zf.read(info)), 'r') as h:
                        def visitor(name,obj):
                            if isinstance(obj,h5py.Dataset): hdf_details.append({'dataset':dataset,'file':info.filename,'key':name,'shape':str(obj.shape),'dtype':str(obj.dtype)})
                        h.visititems(visitor)
                    row['notes'] = 'HDF5; detail array tersedia di hdf5_structure.csv.'
                except Exception as e: row['notes'] = f'Gagal membaca HDF5: {e}'
            records.append(row)

    # Statistik khusus berdasarkan inspeksi struktur mentah
    summary = {
      'archive': str(ZIP_PATH.name), 'audit_timestamp': datetime.now().isoformat(timespec='seconds'),
      'archive_file_count': len(files), 'archive_uncompressed_bytes': sum(i.file_size for i in files),
      'dataset_groups': len(datasets), 'dataset_group_summary': []
    }
    for ds, items in datasets.items():
        data = [i for i in items if Path(i.filename).suffix.lower() in DATA_EXT and '__MACOSX' not in i.filename and '/._' not in i.filename]
        summary['dataset_group_summary'].append({'dataset':ds,'all_files_in_group':len(items),'data_files_excluding_macos_metadata':len(data),
            'extensions':dict(collections.Counter(Path(i.filename).suffix.lower() for i in data)),
            'data_size_bytes':sum(i.file_size for i in data)})

    def write_csv(path, rows):
        if not rows: return
        with open(path,'w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    write_csv(OUT/'file_inventory.csv', records)
    write_csv(OUT/'workbook_sheets.csv', workbook_details)
    write_csv(OUT/'hdf5_structure.csv', hdf_details)
    (OUT/'audit_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

    lines = ['# Laporan Audit Dataset SPS', '', f"Arsip: `{ZIP_PATH.name}`", f"Jumlah berkas dalam arsip: **{len(files)}**", f"Ukuran total tidak terkompresi: **{summary['archive_uncompressed_bytes']/1e6:.2f} MB**", f"Kelompok dataset: **{len(datasets)}**", '', '## Ringkasan kelompok dataset', '', '| Dataset | Berkas data (tanpa metadata macOS) | Ekstensi |', '|---|---:|---|']
    for x in summary['dataset_group_summary']:
        lines.append(f"| {x['dataset']} | {x['data_files_excluding_macos_metadata']} | {', '.join(x['extensions'].keys())} |")
    lines += ['', '## Catatan audit', '', '- Audit ini bersifat **read-only**: tidak mengubah, menghapus, atau memfilter data mentah.', '- File `._*` dan folder `__MACOSX` diperlakukan sebagai metadata macOS, bukan rekaman sinyal.', '- File TXT calibration perlu parsing berbasis kolom dan metadata karena berisi waktu, teks, dan angka dalam satu baris.', '- Workbook Excel dan array HDF5 memiliki struktur internal; rincian sheet dan bentuk array dicatat pada file CSV terpisah.', '- Frekuensi sampling tidak boleh ditebak dari indeks baris. Gunakan metadata dataset atau interval waktu yang benar-benar tersedia.', '- Tahap berikutnya adalah validasi jumlah rekaman, label, nilai hilang, nilai konstan/saturasi, interval sampling, dan kanal sensor sebelum ekspor CSV/JSON bersih.', '', '## File hasil audit', '', '- `file_inventory.csv`: inventaris file data.', '- `workbook_sheets.csv`: nama sheet dan dimensi workbook.', '- `hdf5_structure.csv`: nama array, bentuk, dan tipe data HDF5.', '- `audit_summary.json`: ringkasan mesin-baca.', '- `audit_dataset.py`: skrip untuk mengulang audit.']
    (OUT/'audit_report.md').write_text('\n'.join(lines),encoding='utf-8')
    print('\n'.join(lines[:25]))
    print('\nOutput:', OUT)

if __name__ == '__main__': main()
