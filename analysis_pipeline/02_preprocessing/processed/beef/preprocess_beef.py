#!/usr/bin/env python3
"""
Preprocessing for the Beef Cuts e-nose dataset.
Usage:
    python preprocess_beef.py "e-nose_dataset_12_beef_cuts.xlsx" --out processed_beef

The script preserves raw sensor values and labels. It does NOT apply filtering.
"""
import argparse, json, re
from pathlib import Path
import pandas as pd

SENSOR_ORDER = ["MQ135","MQ136","MQ137","MQ138","MQ2","MQ3","MQ4","MQ5","MQ6","MQ8","MQ9"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_xlsx")
    ap.add_argument("--out", default="processed_beef")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    xls = pd.ExcelFile(args.input_xlsx)
    frames, audit = [], []
    for sheet in xls.sheet_names:
        df = pd.read_excel(args.input_xlsx, sheet_name=sheet)
        df.columns = [str(c).strip() for c in df.columns]
        required = ["Minute","TVC","Label"] + SENSOR_ORDER
        missing_cols = [c for c in required if c not in df.columns]
        if missing_cols:
            raise ValueError(f"{sheet}: missing columns {missing_cols}")
        cut = re.sub(r"^\d+\.", "", sheet).replace("_", " ")
        df.insert(0, "Cut", cut)
        for col in required:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df["Sample_Index"] = range(len(df))
        df = df[["Cut","Sample_Index","Minute","TVC","Label"] + SENSOR_ORDER]
        frames.append(df)
        audit.append({
            "sheet": sheet, "cut": cut, "rows": int(len(df)),
            "missing_cells": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "minute_min": float(df["Minute"].min()),
            "minute_max": float(df["Minute"].max()),
            "minute_unique": int(df["Minute"].nunique())
        })

    combined = pd.concat(frames, ignore_index=True)
    # Drop only completely empty rows. Do not interpolate or smooth sensor channels.
    combined = combined.dropna(how="all")
    combined.to_csv(out / "beef_cuts_clean.csv", index=False, float_format="%.8g")
    for cut, part in combined.groupby("Cut", sort=False):
        filename = re.sub(r"[^a-z0-9]+", "_", cut.lower()).strip("_") + ".csv"
        part.to_csv(out / filename, index=False, float_format="%.8g")

    metadata = {
        "dataset": "Electronic nose dataset for 12 beef cuts",
        "rows": int(len(combined)),
        "columns": list(combined.columns),
        "sensor_channels": SENSOR_ORDER,
        "missing_cells": int(combined.isna().sum().sum()),
        "duplicate_rows": int(combined.duplicated().sum()),
        "sheet_audit": audit,
        "preprocessing_policy": [
            "preserve all sensor values",
            "preserve Minute, TVC and Label",
            "add Sample_Index separately for each beef cut",
            "drop only fully empty rows",
            "no filtering, interpolation, normalization or outlier deletion"
        ]
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))

if __name__ == "__main__":
    main()
