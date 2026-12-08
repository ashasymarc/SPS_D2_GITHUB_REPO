
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("=" * 60)
print("FIR FILTERING - MOVING AVERAGE E-NOSE BEEF")
print("=" * 60)

# Lokasi project
ROOT = Path(__file__).resolve().parents[2]

INPUT = (
    ROOT / "02_preprocessing" /
    "output" / "raw_signal" / "all_raw_signal.csv"
)

OUTPUT = (
    ROOT / "04_fir_convolution" /
    "output" / "moving_average"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

# Parameter FIR
N = 5
coefficients = np.ones(N) / N

# Membaca data
df = pd.read_csv(INPUT)

print(f"\nDataset ditemukan: {INPUT}")
print(f"Total data: {len(df)}")

# Identifikasi kolom sensor
excluded = ["Cut", "Minute", "Sample_Index"]

sensor_cols = [
    col for col in df.columns
    if col not in excluded
    and pd.api.types.is_numeric_dtype(df[col])
]

print(f"Jumlah sensor: {len(sensor_cols)}")
print("Sensor:", sensor_cols)

# Validasi
if "Cut" not in df.columns:
    raise ValueError("Kolom Cut tidak ditemukan!")

if len(sensor_cols) != 11:
    raise ValueError(
        f"Jumlah sensor terdeteksi {len(sensor_cols)}, "
        "periksa kembali struktur CSV."
    )

# Proses filtering setiap jenis daging
filtered_data = []

for cut, group in df.groupby("Cut", sort=False):

    group = group.copy()

    print(f"\nMemfilter: {cut}")

    for sensor in sensor_cols:

        raw = group[sensor].to_numpy(dtype=float)

        # FIR Moving Average
        filtered = np.convolve(
            raw,
            coefficients,
            mode="full"
        )[:len(raw)]

        group[f"{sensor}_Filtered"] = filtered

    filtered_data.append(group)

    # Grafik perbandingan 11 sensor
    fig, axes = plt.subplots(
        11, 1,
        figsize=(14, 22),
        sharex=True
    )

    x = (
        group["Minute"].to_numpy()
        if "Minute" in group.columns
        else np.arange(len(group))
    )

    for i, sensor in enumerate(sensor_cols):

        axes[i].plot(
            x,
            group[sensor],
            label="Raw Signal",
            alpha=0.55,
            linewidth=0.8
        )

        axes[i].plot(
            x,
            group[f"{sensor}_Filtered"],
            label="Filtered Signal",
            linewidth=1.2
        )

        axes[i].set_title(sensor, fontsize=9)
        axes[i].legend(loc="upper right", fontsize=7)
        axes[i].grid(alpha=0.25)

    axes[-1].set_xlabel("Time (Minute)")

    fig.suptitle(
        f"Raw vs FIR Moving Average - {cut}",
        fontsize=14
    )

    plt.tight_layout()

    filename = str(cut).replace(" ", "_").replace("/", "_")

    plt.savefig(
        OUTPUT / f"fir_comparison_{filename}.png",
        dpi=200
    )

    plt.close()

    print(f"Grafik tersimpan: {filename}.png")

# Gabungkan hasil tanpa mencampur urutan kelompok
result = pd.concat(filtered_data, ignore_index=True)

# Simpan hasil
result.to_csv(
    OUTPUT / "beef_fir_filtered.csv",
    index=False
)

print("\n" + "=" * 60)
print("FIR FILTERING BERHASIL")
print("=" * 60)

print(f"Total data: {len(result)}")
print(f"Jumlah jenis daging: {result['Cut'].nunique()}")
print(f"Jumlah sensor: {len(sensor_cols)}")
print(f"Filter: Moving Average FIR N={N}")
print(f"Output: {OUTPUT}")
