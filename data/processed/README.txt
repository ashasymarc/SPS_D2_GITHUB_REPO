# Beef Cuts - 12 CSV files

This package contains one CSV file for each of the 12 sheets in the original Beef Cuts workbook.

Each CSV preserves the original variables:
- Minute
- TVC
- Label
- 11 sensor channels: MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8, MQ9

Additional columns:
- Cut: beef cut name
- Sample_Index: zero-based row index within that cut

No smoothing, filtering, interpolation, normalization, or outlier deletion has been applied. These are structured source data for subsequent DSP experiments.

Copy all 12 CSV files into your project's `input` folder. Keep `metadata.json` as documentation; it is not a CSV input.
