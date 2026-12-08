from pathlib import Path
import io
import zipfile
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------- Configuration ----------------------------
st.set_page_config(
    page_title="SPS Analysis Dashboard",
    page_icon="〰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).parent
INPUT = ROOT / "input"
RESULTS = ROOT / "results"
SENSORS = ["MQ135", "MQ136", "MQ137", "MQ138", "MQ2", "MQ3", "MQ4", "MQ5", "MQ6", "MQ8", "MQ9"]
CUT_FILES = {
    "Inside-Outside": "inside_outside.csv",
    "Round": "round.csv",
    "Top Sirloin": "top_sirloin.csv",
    "Tenderloin": "tenderloin.csv",
    "Flap meat": "flap_meat.csv",
    "Striploin": "striploin.csv",
    "Rib eye": "rib_eye.csv",
    "Skirt meat": "skirt_meat.csv",
    "Brisket": "brisket.csv",
    "Clod Chuck": "clod_chuck.csv",
    "Shin": "shin.csv",
    "Fat": "fat.csv",
}
METHODS = ["Raw", "MA15", "MA61", "Gaussian σ10"]

# ---------------------------- Data loading -----------------------------
@st.cache_data(show_spinner=False)
def load_cut(cut):
    path = INPUT / CUT_FILES[cut]
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    df = pd.read_csv(path)
    required = {"Minute", "Label", *SENSORS}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan pada {path.name}: {sorted(missing)}")
    return df

@st.cache_data(show_spinner=False)
def load_metrics(filename):
    path = RESULTS / filename
    return pd.read_csv(path) if path.exists() else pd.DataFrame()

def odd_reflect_convolve(x, kernel):
    """Centered convolution with odd-symmetric edge extension."""
    x = np.asarray(x, dtype=float)
    radius = len(kernel) // 2
    if radius == 0:
        return x.copy()
    if len(x) <= radius:
        return np.convolve(x, kernel, mode="same")
    left = 2*x[0] - x[1:radius+1][::-1]
    right = 2*x[-1] - x[-radius-1:-1][::-1]
    padded = np.concatenate([left, x, right])
    return np.convolve(padded, kernel, mode="valid")

def filter_signal(x, method):
    x = np.asarray(x, dtype=float)
    if method == "Raw":
        return x.copy()
    if method == "MA15":
        return odd_reflect_convolve(x, np.ones(15) / 15)
    if method == "MA61":
        return odd_reflect_convolve(x, np.ones(61) / 61)
    if method == "Gaussian σ10":
        radius, sigma = 40, 10.0
        k = np.arange(-radius, radius + 1)
        kernel = np.exp(-0.5 * (k / sigma) ** 2)
        kernel /= kernel.sum()
        return odd_reflect_convolve(x, kernel)
    return x.copy()

def fft_spectrum(x, dt_min=1.0):
    """Linear detrend + periodic Hann + one-sided real FFT."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    t = np.arange(n, dtype=float)
    slope, intercept = np.polyfit(t, x, 1)
    detrended = x - (slope*t + intercept)
    window = 0.5 - 0.5*np.cos(2*np.pi*np.arange(n)/n)
    spectrum = np.fft.rfft(detrended * window)
    freq = np.fft.rfftfreq(n, d=dt_min)  # cycles/minute
    amp = np.abs(spectrum) / window.sum()
    if len(amp) > 2:
        amp[1:-1] *= 2
    return freq, amp

def residual_snr_proxy(raw, filtered):
    residual = np.asarray(raw) - np.asarray(filtered)
    numerator = np.sum(np.asarray(filtered)**2)
    denominator = np.sum(residual**2)
    if denominator <= 0:
        return np.nan
    return 10*np.log10(numerator/denominator)

def metric_cards(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)

# ------------------------------- Styling --------------------------------
st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
[data-testid="stMetric"] {background: #f4f7fb; border: 1px solid #e4eaf2;
    padding: 14px 16px; border-radius: 12px;}
section[data-testid="stSidebar"] {background: #f5f7fb;}
h1, h2, h3 {letter-spacing: -0.02em;}
.small-note {color: #64748b; font-size: 0.88rem;}
</style>
""", unsafe_allow_html=True)

# -------------------------------- Sidebar -------------------------------
st.sidebar.title("SPS ANALYSIS")
st.sidebar.caption("Electronic Nose • Beef Cuts • Signal Processing")
page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Signal Explorer", "Filtering Analysis", "FFT Analysis",
     "Sensor & Cut Comparison", "Dataset & Export"],
)
st.sidebar.divider()
selected_cut = st.sidebar.selectbox("Beef cut", list(CUT_FILES.keys()), index=8)
selected_sensor = st.sidebar.selectbox("Sensor channel", SENSORS, index=0)
st.sidebar.caption("Sampling: 1 sample/minute • Δt = 60 seconds")

try:
    df = load_cut(selected_cut)
except Exception as exc:
    st.error(f"Gagal memuat dataset: {exc}")
    st.info("Pastikan seluruh 12 CSV berada di folder input/.")
    st.stop()

raw = df[selected_sensor].astype(float).to_numpy()
minute = df["Minute"].to_numpy()
label = df["Label"].to_numpy()
filt = {m: filter_signal(raw, m) for m in METHODS}

# ------------------------------- Overview -------------------------------
if page == "Overview":
    st.title("SPS Analysis Dashboard")
    st.markdown("**Signal processing and exploratory analysis of electronic-nose measurements across 12 beef cuts.**")
    st.caption("Dashboard interaktif untuk meninjau sinyal mentah, filtering FIR, Gaussian smoothing, dan karakteristik frekuensi.")
    all_data = []
    for cut, filename in CUT_FILES.items():
        d = load_cut(cut)
        all_data.append({"Cut": cut, "Samples": len(d), "Sensors": len(SENSORS),
                         "Start (min)": d["Minute"].min(), "End (min)": d["Minute"].max()})
    inventory = pd.DataFrame(all_data)
    metric_cards([
        ("Beef cuts", "12", "Jumlah jenis potongan daging dalam dataset"),
        ("Sensor channels", "11", "MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8, MQ9"),
        ("Cut-sensor pairs", "132", "12 cuts × 11 sensor channels"),
        ("Samples / cut", f"{len(df):,}", "Jumlah sampel pada dataset yang dipilih"),
    ])
    st.subheader("Dataset coverage")
    c1, c2 = st.columns([1.25, 1])
    with c1:
        fig = px.bar(inventory, x="Cut", y="Samples", color="Samples",
                     color_continuous_scale="Blues", title="Jumlah sampel per beef cut")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Samples")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("**Dataset overview**")
        st.dataframe(inventory, use_container_width=True, hide_index=True)
    st.subheader(f"Current signal preview • {selected_cut} / {selected_sensor}")
    preview = pd.DataFrame({"Minute": minute, "Raw": raw, "MA15": filt["MA15"],
                             "MA61": filt["MA61"], "Gaussian σ10": filt["Gaussian σ10"]})
    fig = go.Figure()
    for name in ["Raw", "MA15", "MA61", "Gaussian σ10"]:
        fig.add_trace(go.Scatter(x=preview["Minute"], y=preview[name], name=name, mode="lines"))
    fig.update_layout(height=430, xaxis_title="Time (minute)", yaxis_title="Sensor reading (file units)",
                      hovermode="x unified", legend_title="Signal")
    st.plotly_chart(fig, use_container_width=True)
    st.info("Interpretation note: changes in the sensor signal may include slow trends and transients. They should not automatically be classified as noise.")

# ---------------------------- Signal Explorer ---------------------------
elif page == "Signal Explorer":
    st.title("Signal Explorer")
    st.caption("Eksplorasi sinyal pada domain waktu dengan pilihan kanal, rentang waktu, dan label.")
    max_min = int(np.nanmax(minute))
    time_range = st.slider("Rentang waktu (menit)", 1, max_min, (1, min(max_min, 600)))
    show_label = st.checkbox("Tampilkan batas transisi label", value=True)
    mask = (minute >= time_range[0]) & (minute <= time_range[1])
    signal_view = pd.DataFrame({"Minute": minute[mask], "Raw": raw[mask],
                                "Label": label[mask]})
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=signal_view["Minute"], y=signal_view["Raw"],
                             name="Raw signal", mode="lines", line=dict(width=1.25)))
    if show_label:
        transitions = np.where(np.diff(label) != 0)[0]
        for idx in transitions:
            xline = minute[idx+1]
            if time_range[0] <= xline <= time_range[1]:
                fig.add_vline(x=xline, line_dash="dash", line_color="#d97706",
                              annotation_text=f"Label {label[idx]}→{label[idx+1]}",
                              annotation_position="top")
    fig.update_layout(height=480, xaxis_title="Time (minute)",
                      yaxis_title="Sensor reading (file units)", hovermode="x")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Signal statistics")
    metric_cards([
        ("Mean", f"{np.mean(raw):.4f}", "Rata-rata seluruh sampel pada kanal terpilih"),
        ("Standard deviation", f"{np.std(raw, ddof=1):.4f}", "Simpangan baku sampel"),
        ("Minimum", f"{np.min(raw):.4f}", "Nilai minimum"),
        ("Maximum", f"{np.max(raw):.4f}", "Nilai maksimum"),
    ])
    st.dataframe(signal_view, use_container_width=True, hide_index=True)

# --------------------------- Filtering Analysis -------------------------
elif page == "Filtering Analysis":
    st.title("Filtering Analysis")
    st.caption("Perbandingan sinyal mentah dengan MA15, MA61, dan Gaussian σ10.")
    method = st.selectbox("Pilih metode filter", METHODS[1:], index=0)
    filtered = filt[method]
    residual = raw - filtered
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=minute, y=raw, name="Raw", opacity=.55, line=dict(width=1)))
    fig.add_trace(go.Scatter(x=minute, y=filtered, name=method, line=dict(width=2)))
    fig.update_layout(height=470, xaxis_title="Time (minute)",
                      yaxis_title="Sensor reading (file units)", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
    snr = residual_snr_proxy(raw, filtered)
    metric_cards([
        ("Residual RMS", f"{np.sqrt(np.mean(residual**2)):.5f}", "RMS dari selisih raw dan filtered"),
        ("Residual STD", f"{np.std(residual, ddof=1):.5f}", "Simpangan baku residual"),
        ("Filtered STD", f"{np.std(filtered, ddof=1):.5f}", "Simpangan baku sinyal hasil filter"),
        ("SNR proxy", f"{snr:.2f} dB", "Proxy berbasis residual, bukan SNR fisik terukur"),
    ])
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=minute, y=residual, name="Residual", line=dict(color="#b45309", width=1)))
    fig2.add_hline(y=0, line_dash="dot", line_color="gray")
    fig2.update_layout(height=300, title="Residual signal (Raw − Filtered)",
                       xaxis_title="Time (minute)", yaxis_title="Residual")
    st.plotly_chart(fig2, use_container_width=True)
    st.warning("SNR pada dashboard adalah smoothing proxy: 10 log10(Σ filtered² / Σ(raw − filtered)²). Karena tidak tersedia clean reference signal, nilai ini bukan SNR fisik yang terukur.")
    st.subheader("All-method comparison")
    compare = pd.DataFrame({
        "Method": METHODS,
        "Residual RMS": [np.sqrt(np.mean((raw-filt[m])**2)) for m in METHODS],
        "Residual STD": [np.std(raw-filt[m], ddof=1) for m in METHODS],
        "SNR proxy (dB)": [residual_snr_proxy(raw, filt[m]) if m != "Raw" else np.nan for m in METHODS],
        "Filtered STD": [np.std(filt[m], ddof=1) for m in METHODS],
    })
    st.dataframe(compare.round(5), use_container_width=True, hide_index=True)
    st.download_button("Download filtering comparison (CSV)", compare.to_csv(index=False).encode(),
                       file_name=f"{selected_cut}_{selected_sensor}_filtering.csv", mime="text/csv")

# ------------------------------ FFT Analysis ----------------------------
elif page == "FFT Analysis":
    st.title("FFT Analysis")
    st.caption("Analisis spektrum satu sisi dari sinyal yang telah di-detrend secara linear dan diberi periodic Hann window.")
    method = st.selectbox("Signal series", METHODS, index=0)
    signal = filt[method]
    freq, amp = fft_spectrum(signal, dt_min=1.0)
    positive = freq > 0
    spec = pd.DataFrame({"Frequency (cycles/min)": freq[positive],
                         "Amplitude": amp[positive]})
    fig = px.line(spec, x="Frequency (cycles/min)", y="Amplitude",
                  title=f"One-sided amplitude spectrum • {selected_cut} / {selected_sensor} / {method}")
    fig.update_layout(height=480)
    st.plotly_chart(fig, use_container_width=True)
    if len(spec):
        peak_idx = spec["Amplitude"].idxmax()
        peak_freq = float(spec.loc[peak_idx, "Frequency (cycles/min)"])
        peak_amp = float(spec.loc[peak_idx, "Amplitude"])
        centroid = float((spec["Frequency (cycles/min)"]*spec["Amplitude"]).sum() /
                         max(spec["Amplitude"].sum(), 1e-15))
    else:
        peak_freq, peak_amp, centroid = np.nan, np.nan, np.nan
    metric_cards([
        ("Peak frequency", f"{peak_freq:.6f} cyc/min", "Frekuensi pada puncak spektrum non-DC"),
        ("Peak amplitude", f"{peak_amp:.5f}", "Amplitudo spektrum satu sisi"),
        ("Spectral centroid", f"{centroid:.6f} cyc/min", "Rata-rata frekuensi berbobot amplitudo"),
        ("Nyquist", "0.5 cyc/min", "Sampling interval 1 menit"),
    ])
    st.info("Frekuensi spektral menggambarkan variasi temporal sensor. Puncak FFT tidak dengan sendirinya mengidentifikasi senyawa kimia.")
    st.download_button("Download FFT spectrum (CSV)", spec.to_csv(index=False).encode(),
                       file_name=f"{selected_cut}_{selected_sensor}_{method.replace(' ','_')}_fft.csv",
                       mime="text/csv")

# ----------------------- Sensor & Cut Comparison ------------------------
elif page == "Sensor & Cut Comparison":
    st.title("Sensor & Cut Comparison")
    tab1, tab2, tab3 = st.tabs(["Sensor comparison", "Beef-cut comparison", "Precomputed metrics"])
    filt_metrics = load_metrics("filtering_metrics.csv")
    fft_metrics = load_metrics("fft_metrics.csv")
    with tab1:
        st.markdown("Bandingkan nilai rata-rata dan variasi antar-kanal sensor untuk satu jenis potongan daging.")
        means = pd.DataFrame({"Sensor": SENSORS,
                              "Mean": [load_cut(selected_cut)[s].mean() for s in SENSORS],
                              "STD": [load_cut(selected_cut)[s].std() for s in SENSORS]})
        fig = px.bar(means, x="Sensor", y="Mean", color="STD",
                     color_continuous_scale="Teal", title=f"Mean sensor reading • {selected_cut}")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(means.round(4), use_container_width=True, hide_index=True)
    with tab2:
        st.markdown("Bandingkan satu sensor pada seluruh 12 beef cuts.")
        rows = []
        for cut in CUT_FILES:
            d = load_cut(cut)
            rows.append({"Cut": cut, "Mean": d[selected_sensor].mean(),
                         "STD": d[selected_sensor].std(), "Min": d[selected_sensor].min(),
                         "Max": d[selected_sensor].max()})
        comp = pd.DataFrame(rows)
        fig = px.bar(comp, x="Cut", y="Mean", color="STD", color_continuous_scale="Blues",
                     title=f"{selected_sensor}: mean reading across beef cuts")
        fig.update_layout(xaxis_title="", yaxis_title="Mean sensor reading (file units)")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(comp.round(4), use_container_width=True, hide_index=True)
    with tab3:
        if not filt_metrics.empty:
            st.markdown("**Filtering metrics**")
            cut_filter = st.selectbox("Cut for filtering metrics", sorted(filt_metrics["Cut"].unique()))
            fm = filt_metrics[filt_metrics["Cut"].str.lower() == cut_filter.lower()]
            st.dataframe(fm, use_container_width=True, hide_index=True)
        if not fft_metrics.empty:
            st.markdown("**FFT metrics**")
            cut_fft = st.selectbox("Cut for FFT metrics", sorted(fft_metrics["Cut"].unique()))
            sensor_fft = st.selectbox("Sensor for FFT metrics", SENSORS, key="fft_metric_sensor")
            method_fft = st.selectbox("Series for FFT metrics", METHODS, key="fft_metric_method")
            sub = fft_metrics[
                (fft_metrics["Cut"].str.lower() == cut_fft.lower()) &
                (fft_metrics["Sensor"] == sensor_fft) &
                (fft_metrics["Series"] == method_fft)
            ]
            st.dataframe(sub, use_container_width=True, hide_index=True)
        st.caption("Tabel ini menampilkan metrik hasil analisis yang sudah tersedia dalam project, bukan hasil estimasi baru.")

# ---------------------------- Dataset & Export ---------------------------
elif page == "Dataset & Export":
    st.title("Dataset & Export")
    st.caption("Pemeriksaan struktur data, label, dan unduhan hasil.")
    metric_cards([
        ("Rows", f"{len(df):,}", "Jumlah baris pada cut terpilih"),
        ("Columns", str(len(df.columns)), "Jumlah kolom pada file CSV"),
        ("Label classes", str(df["Label"].nunique()), "Jumlah kelas label"),
        ("Missing values", str(int(df.isna().sum().sum())), "Total nilai kosong pada file"),
    ])
    st.subheader("Dataset preview")
    st.dataframe(df.head(100), use_container_width=True, hide_index=True)
    st.subheader("Label distribution")
    label_counts = df["Label"].value_counts().sort_index().rename_axis("Label").reset_index(name="Samples")
    fig = px.bar(label_counts, x="Label", y="Samples", color="Label", title="Sample count per label")
    st.plotly_chart(fig, use_container_width=True)
    st.download_button("Download selected raw dataset (CSV)", df.to_csv(index=False).encode(),
                       file_name=CUT_FILES[selected_cut], mime="text/csv")
    st.subheader("Download project result tables")
    for filename, label_text in [
        ("filtering_metrics.csv", "Filtering metrics"),
        ("fft_metrics.csv", "FFT metrics"),
        ("filter_comparison.csv", "Filter comparison"),
        ("dft_fft_metrics.csv", "DFT / FFT metrics"),
    ]:
        path = RESULTS / filename
        if path.exists():
            st.download_button(f"Download {label_text}", path.read_bytes(),
                               file_name=filename, mime="text/csv", key=f"dl_{filename}")

st.sidebar.divider()
st.sidebar.caption("SPS • Data-driven signal analysis")
st.sidebar.caption("12 cuts · 11 channels · 132 channel records")
