
import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# 1. KONFIGURASI DIREKTORI
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

file_path = (
    BASE_DIR
    / "analysis_pipeline"
    / "02_preprocessing"
    / "raw"
    / "e-nose_dataset_12_beef_cuts.xlsx"
)

output_dir = (
    BASE_DIR
    / "analysis_pipeline"
    / "02_preprocessing"
    / "output"
    / "raw_signal"
)

# Membuat folder output otomatis
os.makedirs(output_dir, exist_ok=True)

# =====================================================
# 2. MEMBACA DATASET
# =====================================================

if not file_path.exists():
    raise FileNotFoundError(
        f"Dataset tidak ditemukan: {file_path}"
    )

excel = pd.ExcelFile(file_path)

print("=" * 55)
print("RAW SIGNAL ANALYSIS - E-NOSE BEEF DATASET")
print("=" * 55)

print("\nDataset berhasil ditemukan!")
print("Jumlah sheet:", len(excel.sheet_names))
print("Daftar sheet:", excel.sheet_names)

# =====================================================
# 3. KONFIGURASI SENSOR
# =====================================================

sensors = [
    "MQ135", "MQ136", "MQ137", "MQ138",
    "MQ2", "MQ3", "MQ4", "MQ5", "MQ6",
    "MQ8", "MQ9"
]

# Menyimpan seluruh data
all_data = []

# =====================================================
# 4. ANALISIS RAW SIGNAL SETIAP JENIS DAGING
# =====================================================

for sheet in excel.sheet_names:

    print(f"\nMemproses: {sheet}")

    df = pd.read_excel(file_path, sheet_name=sheet)

    # Menghapus spasi pada nama kolom
    df.columns = df.columns.astype(str).str.strip()

    # Memastikan kolom sensor tersedia
    available_sensors = [
        sensor for sensor in sensors
        if sensor in df.columns
    ]

    if not available_sensors:
        print("Tidak ada kolom sensor ditemukan. Dilewati.")
        continue

    # Konversi data sensor ke numerik
    for sensor in available_sensors:
        df[sensor] = pd.to_numeric(
            df[sensor], errors="coerce"
        )

    # Mengambil nama jenis potongan
    cut_name = sheet.split(".", 1)[-1].replace("_", " ")

    # =================================================
    # 5. MEMBUAT GRAFIK RAW SIGNAL
    # =================================================

    fig, axes = plt.subplots(
        len(available_sensors),
        1,
        figsize=(14, 3 * len(available_sensors)),
        sharex=True
    )

    if len(available_sensors) == 1:
        axes = [axes]

    x_axis = (
        df["Minute"]
        if "Minute" in df.columns
        else df.index
    )

    for ax, sensor in zip(axes, available_sensors):

        ax.plot(
            x_axis,
            df[sensor],
            linewidth=0.8
        )

        ax.set_title(sensor)
        ax.set_ylabel("Sensor Reading")
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Minute / Sample Index")

    fig.suptitle(
        f"Raw Signal - {cut_name}",
        fontsize=16
    )

    plt.tight_layout()

    # Simpan grafik
    safe_name = (
        cut_name.replace(" ", "_").replace("-", "_")
    )

    graph_path = (
        output_dir / f"raw_signal_{safe_name}.png"
    )

    plt.savefig(
        graph_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # =================================================
    # 6. MENYIMPAN DATA RAW SIGNAL
    # =================================================

    df["Cut"] = cut_name

    all_data.append(df)

    print(f"Grafik tersimpan: {graph_path.name}")

# =====================================================
# 7. MENGGABUNGKAN SELURUH DATA
# =====================================================

if all_data:

    combined_data = pd.concat(
        all_data,
        ignore_index=True
    )

    csv_path = output_dir / "all_raw_signal.csv"

    combined_data.to_csv(
        csv_path,
        index=False
    )

    print("\n" + "=" * 55)
    print("RAW SIGNAL ANALYSIS BERHASIL")
    print("=" * 55)

    print("Total data:", len(combined_data))
    print("Jumlah jenis daging:", combined_data["Cut"].nunique())
    print("Jumlah sensor:", len(sensors))
    print("Folder output:", output_dir)

else:
    print("Tidak ada data yang berhasil diproses.")
