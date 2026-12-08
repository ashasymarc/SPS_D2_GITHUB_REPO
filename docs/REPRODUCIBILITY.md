# Reproducibility notes

Items to verify before final submission:

1. Record the exact mathematical definition of `roughness` in the script that generates `Filter_Comparison_All_132_Channels.csv`.
2. Record the exact numerical edges used for Low, Mid, and High spectral bands in the FFT metrics script.
3. Run the Streamlit dashboard locally and test all six pages and export controls.
4. Run Python unit tests in the target environment.
5. Compile and run Rust tests with `rustc`/Cargo; cross-check Python and Rust outputs before claiming parity.
6. Confirm author identity, student number, course, and instructor details on the LaTeX title page.
