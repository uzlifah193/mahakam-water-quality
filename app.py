# app.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from streamlit_option_menu import option_menu
from model import load_data, predict_tss, get_status, get_latest_status
import streamlit.components.v1 as components

# =============================================
# Konfigurasi halaman
# =============================================
st.set_page_config(
    page_title="Pemantauan Kualitas Air Sungai Mahakam",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================
# CSS Custom - Dark Theme
# =============================================
st.markdown("""
<style>
    /* Background utama */
    .stApp {
        background-color: #f5f7fa;
        color: #1a1f2e;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e0e4e8;
    }
    
    /* Metric cards */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e0e4e8;
        border-radius: 12px;
        padding: 20px;
        margin: 5px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #0277bd;
        margin: 5px 0;
    }
    
    .metric-label {
        font-size: 12px;
        color: #6b7785;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .metric-status {
        font-size: 13px;
        font-weight: 600;
        margin-top: 5px;
    }
    
    /* Status badges */
    .badge-memenuhi {
        background-color: #e8f5e9;
        color: #2e7d32;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        border: 1px solid #4caf50;
    }
    .badge-ringan {
        background-color: #e3f2fd;
        color: #1565c0;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        border: 1px solid #4472C4;
    }
    .badge-sedang {
        background-color: #fff8e1;
        color: #f57f17;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        border: 1px solid #ffd600;
    }
    .badge-berat {
        background-color: #ffebee;
        color: #c62828;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        border: 1px solid #f44336;
    }
    
    /* Section headers */
    .section-header {
        font-size: 14px;
        font-weight: 600;
        color: #4a5568;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 15px 0 10px 0;
        padding-bottom: 5px;
        border-bottom: 1px solid #e0e4e8;
    }
    
    /* Info card */
    .info-card {
        background-color: #ffffff;
        border: 1px solid #e0e4e8;
        border-radius: 10px;
        padding: 15px;
        margin: 8px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    
    /* Warning card */
    .warning-card {
        background-color: #fffbf0;
        border-left: 3px solid #ffd600;
        border-radius: 0 8px 8px 0;
        padding: 10px 15px;
        margin: 5px 0;
    }
    
    .alert-card {
        background-color: #fff5f5;
        border-left: 3px solid #f44336;
        border-radius: 0 8px 8px 0;
        padding: 10px 15px;
        margin: 5px 0;
    }
    
    /* Hide streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Plotly chart background */
    .js-plotly-plot {
        border-radius: 10px;
    }
    
    /* Divider */
    hr {
        border-color: #e0e4e8;
    }
</style>
""", unsafe_allow_html=True)

# =============================================
# Load data
# =============================================
@st.cache_data
def get_data():
    return load_data('data/TSS_Mahakam_clean.csv')

df = get_data()
forecast = predict_tss(df, n_steps=30)
latest = get_latest_status(df)

# Hitung ringkasan prediksi
pred_mean = round(forecast['TSS_predicted'].mean(), 2)
pred_max = round(forecast['TSS_predicted'].max(), 2)
pred_min = round(forecast['TSS_predicted'].min(), 2)
pred_trend = "📈 Meningkat" if forecast['TSS_predicted'].iloc[-1] > forecast['TSS_predicted'].iloc[0] else "📉 Menurun"

# Status badge helper
def get_badge(status):
    if 'Memenuhi' in status:
        return f'<span class="badge-memenuhi">{status}</span>'
    elif 'Ringan' in status:
        return f'<span class="badge-ringan">{status}</span>'
    elif 'Sedang' in status:
        return f'<span class="badge-sedang">{status}</span>'
    else:
        return f'<span class="badge-berat">{status}</span>'

# =============================================
# SIDEBAR
# =============================================
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 15px 0;">
        <div style="font-size:32px">🌊</div>
        <div style="font-weight:700; font-size:16px; color:#4fc3f7">SUNGAI MAHAKAM</div>
        <div style="font-size:11px; color:#8899aa">Sistem Pemantauan Kualitas Air</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Peta Sebaran TSS", "Time Series", "Stasiun ONLIMO", "Early Warning", "Prediksi"],
        icons=["grid-1x2-fill", "map-fill", "graph-up", "broadcast", "bell-fill", "clock-history"],
        default_index=0,
        styles={
            "container": {"background-color": "transparent", "padding": "0"},
            "icon": {"color": "#4fc3f7", "font-size": "14px"},
            "nav-link": {
                "font-size": "13px",
                "color": "#8899aa",
                "border-radius": "8px",
                "margin": "2px 0"
            },
            "nav-link-selected": {
                "background-color": "#1e3a5f",
                "color": "#4fc3f7",
                "font-weight": "600"
            },
        }
    )
    
    st.markdown("---")
    
    # Keterangan status
    st.markdown('<div class="section-header">Keterangan Status</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:12px; color:#8899aa">
        <div style="margin:4px 0">🟢 IP 0–1: Memenuhi Baku Mutu</div>
        <div style="margin:4px 0">🔵 IP 1–5: Cemar Ringan</div>
        <div style="margin:4px 0">🟡 IP 5–10: Cemar Sedang</div>
        <div style="margin:4px 0">🔴 IP ≥10: Cemar Berat</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown(f"""
    <div style="font-size:10px; color:#556677; text-align:center">
        Sistem Informasi Kualitas Air<br>Sungai Mahakam<br>
        © 2026 All rights reserved.
    </div>
    """, unsafe_allow_html=True)

# =============================================
# HEADER
# =============================================
col_h1, col_h2, col_h3 = st.columns([2, 2, 1])
with col_h1:
    st.markdown("""
    <div>
        <div style="font-size:22px; font-weight:700; color:#4fc3f7">
            PEMANTAUAN KUALITAS AIR SUNGAI MAHAKAM
        </div>
        <div style="font-size:12px; color:#8899aa">
            Integrasi Sentinel-2 & ONLIMO | Algoritma Budhiman (2004)
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_h3:
    st.markdown(f"""
    <div style="text-align:right; color:#8899aa; font-size:12px">
        <div>📅 {latest['date']}</div>
        <div>🕐 Update Terakhir</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# =============================================
# HALAMAN DASHBOARD
# =============================================
if selected == "Dashboard":
    
    # Metric cards
    col1, col2, col3, col4 = st.columns(4)
    
    status_text = latest['status'].split(' (IP')[0]
    ip_text = latest['status'].split('IP: ')[1].replace(')', '') if 'IP:' in latest['status'] else ''
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">💧 TSS Terkini</div>
            <div class="metric-value">{latest['tss']} mg/L</div>
            <div>{get_badge(latest['status'])}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        status_pred, _ = get_status(pred_mean)
        delta = round(pred_mean - latest['tss'], 2)
        delta_str = f"↑ {delta} mg/L" if delta > 0 else f"↓ {abs(delta)} mg/L"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🔮 Prediksi 30 Hari</div>
            <div class="metric-value">{pred_mean} mg/L</div>
            <div style="font-size:12px; color:{'#f44336' if delta > 0 else '#4caf50'}">{delta_str}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📊 Status Mutu</div>
            <div class="metric-value" style="font-size:20px">{status_text}</div>
            <div style="font-size:12px; color:#8899aa">IP: {ip_text}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📡 Stasiun Aktif</div>
            <div class="metric-value">1 Stasiun</div>
            <div style="font-size:12px; color:#4caf50">● Online</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 2: Peta + Info Stasiun
    col_map, col_info = st.columns([2, 1])
    
    with col_map:
        st.markdown('<div class="section-header">🗺️ Peta Sebaran TSS Sungai Mahakam</div>', unsafe_allow_html=True)
        components.iframe(
            src="https://ee-uzlifahputri03aulia.projects.earthengine.app/view/mahakam-tss-monitor",
            height=380,
            scrolling=False
        )
    
    with col_info:
        st.markdown('<div class="section-header">📍 Informasi Stasiun</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="info-card">
            <div style="color:#4caf50; font-size:12px; margin-bottom:8px">● Online</div>
            <div style="font-weight:600; color:#e0e6f0; margin-bottom:12px">Stasiun Mahakam Samarinda</div>
            <div style="font-size:12px; color:#8899aa; margin:4px 0">
                📍 Koordinat: 0.5413°S, 117.1530°E
            </div>
            <div style="font-size:12px; color:#8899aa; margin:4px 0">
                💧 TSS Terkini: <span style="color:#4fc3f7">{latest['tss']} mg/L</span>
            </div>
            <div style="font-size:12px; color:#8899aa; margin:4px 0">
                📊 Status: {get_badge(latest['status'])}
            </div>
            <div style="font-size:12px; color:#8899aa; margin:4px 0">
                🕐 Update: {latest['date']}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-header" style="margin-top:15px">⚠️ Peringatan Terkini</div>', unsafe_allow_html=True)
        
        # Early warning berdasarkan status terkini
        if 'Berat' in latest['status']:
            st.markdown(f"""
            <div class="alert-card">
                <div style="color:#f44336; font-size:12px; font-weight:600">🚨 TSS Cemar Berat</div>
                <div style="color:#8899aa; font-size:11px">TSS melebihi 10x baku mutu</div>
                <div style="color:#556677; font-size:11px">{latest['date']}</div>
            </div>
            """, unsafe_allow_html=True)
        elif 'Sedang' in latest['status']:
            st.markdown(f"""
            <div class="warning-card">
                <div style="color:#ffd600; font-size:12px; font-weight:600">⚠️ TSS Cemar Sedang</div>
                <div style="color:#8899aa; font-size:11px">TSS antara 5–10x baku mutu</div>
                <div style="color:#556677; font-size:11px">{latest['date']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background:#0d1b2a; border-left:3px solid #4fc3f7; border-radius:0 8px 8px 0; padding:10px 15px; margin:5px 0">
                <div style="color:#4fc3f7; font-size:12px; font-weight:600">ℹ️ Kondisi Normal</div>
                <div style="color:#8899aa; font-size:11px">TSS dalam batas wajar</div>
                <div style="color:#556677; font-size:11px">{latest['date']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Ringkasan prediksi
        st.markdown('<div class="section-header" style="margin-top:15px">🔮 Ringkasan Prediksi 30 Hari</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="info-card">
            <div style="display:flex; justify-content:space-between; margin:4px 0">
                <span style="color:#8899aa; font-size:12px">Rata-rata</span>
                <span style="color:#4fc3f7; font-size:12px">{pred_mean} mg/L</span>
            </div>
            <div style="display:flex; justify-content:space-between; margin:4px 0">
                <span style="color:#8899aa; font-size:12px">Maksimum</span>
                <span style="color:#f44336; font-size:12px">{pred_max} mg/L</span>
            </div>
            <div style="display:flex; justify-content:space-between; margin:4px 0">
                <span style="color:#8899aa; font-size:12px">Minimum</span>
                <span style="color:#4caf50; font-size:12px">{pred_min} mg/L</span>
            </div>
            <div style="display:flex; justify-content:space-between; margin:4px 0">
                <span style="color:#8899aa; font-size:12px">Tren</span>
                <span style="color:#ffd600; font-size:12px">{pred_trend}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 3: Time Series + Distribusi
    col_ts, col_dist = st.columns([2, 1])
    
    with col_ts:
        st.markdown('<div class="section-header">📈 Time Series TSS & Prediksi 30 Hari</div>', unsafe_allow_html=True)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'], y=df['TSS_mean'],
            mode='lines+markers',
            name='TSS Aktual',
            line=dict(color='#0277bd', width=2),
            marker=dict(size=4),
            hovertemplate='%{x|%d %b %Y}<br>TSS: %{y:.1f} mg/L<extra></extra>'
        ))
        fig.add_trace(go.Scatter(
            x=pd.concat([df['date'], df['date'][::-1]]),
            y=pd.concat([df['TSS_p75'], df['TSS_p25'][::-1]]),
            fill='toself',
            fillcolor='rgba(79,195,247,0.1)',
            line=dict(color='rgba(255,255,255,0)'),
            name='Rentang P25-P75',
            hoverinfo='skip'
        ))
        fig.add_trace(go.Scatter(
            x=forecast['date'], y=forecast['TSS_predicted'],
            mode='lines',
            name='Prediksi TSS',
            line=dict(color='#ffd600', width=2, dash='dash'),
            hovertemplate='%{x|%d %b %Y}<br>Prediksi: %{y:.1f} mg/L<extra></extra>'
        ))
        fig.add_hline(y=50, line_dash='dot', line_color='#4caf50',
                      annotation_text='Baku Mutu (50 mg/L)',
                      annotation_font_color='#4caf50')
        
        fig.update_layout(
            height=300,
            paper_bgcolor='#0d1b2a',
            plot_bgcolor='#0d1b2a',
            font=dict(color='#4a5568'),
            xaxis=dict(gridcolor='#e0e4e8', title='Tanggal'),
            yaxis=dict(gridcolor='#e0e4e8', title='TSS (mg/L)'),
            legend=dict(
                orientation='h', yanchor='bottom', y=1.02,
                bgcolor='rgba(0,0,0,0)', font=dict(size=11)
            ),
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col_dist:
        st.markdown('<div class="section-header">📊 Distribusi Status Historis</div>', unsafe_allow_html=True)
        
        df['status_cat'] = df['TSS_mean'].apply(
            lambda x: get_status(x)[0].split(' (IP')[0]
        )
        status_count = df['status_cat'].value_counts().reset_index()
        status_count.columns = ['Status', 'Jumlah']
        
        color_map = {
            'Memenuhi Baku Mutu': '#4caf50',
            'Cemar Ringan': '#4472C4',
            'Cemar Sedang': '#ffd600',
            'Cemar Berat': '#f44336'
        }
        
        fig2 = px.pie(
            status_count, values='Jumlah', names='Status',
            color='Status', color_discrete_map=color_map,
            hole=0.4
        )
        fig2.update_layout(
            height=300,
            paper_bgcolor='#0d1b2a',
            font=dict(color='#4a5568'),
            legend=dict(font=dict(size=10)),
            margin=dict(l=0, r=0, t=10, b=0),
            annotations=[dict(
                text=f'Total<br>{len(df)}',
                x=0.5, y=0.5,
                font=dict(size=14, color='#0277bd'),
                showarrow=False
            )]
        )
        st.plotly_chart(fig2, use_container_width=True)

# =============================================
# HALAMAN PETA
# =============================================
elif selected == "Peta Sebaran TSS":
    st.markdown('<div class="section-header">🗺️ Peta Sebaran TSS Sungai Mahakam</div>', unsafe_allow_html=True)
    st.caption(f"Data terbaru: 21 Mei 2026 | Algoritma Budhiman (2004) | Sentinel-2 SR")
    components.iframe(
        src="https://ee-uzlifahputri03aulia.projects.earthengine.app/view/mahakam-tss-monitor",
        height=600,
        scrolling=False
    )

# =============================================
# HALAMAN TIME SERIES
# =============================================
elif selected == "Time Series":
    st.markdown('<div class="section-header">📈 Analisis Time Series TSS</div>', unsafe_allow_html=True)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'], y=df['TSS_mean'],
        mode='lines+markers',
        name='TSS Aktual',
        line=dict(color='#0277bd', width=2),
        marker=dict(size=5),
    ))
    fig.add_trace(go.Scatter(
        x=pd.concat([df['date'], df['date'][::-1]]),
        y=pd.concat([df['TSS_p75'], df['TSS_p25'][::-1]]),
        fill='toself',
        fillcolor='rgba(79,195,247,0.1)',
        line=dict(color='rgba(255,255,255,0)'),
        name='Rentang P25-P75'
    ))
    fig.add_hline(y=50, line_dash='dot', line_color='#4caf50',
                  annotation_text='Baku Mutu Kelas II (50 mg/L)')
    fig.update_layout(
        height=450,
        paper_bgcolor='#0d1b2a',
        plot_bgcolor='#0d1b2a',
        font=dict(color='#4a5568'),
        xaxis=dict(gridcolor='#1e2d3d'),
        yaxis=dict(gridcolor='#1e2d3d', title='TSS (mg/L)'),
        margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabel data historis
    st.markdown('<div class="section-header">📋 Data Historis</div>', unsafe_allow_html=True)
    df_display = df[['date', 'TSS_mean', 'TSS_median', 'TSS_p25', 'TSS_p75', 'TSS_count']].copy()
    df_display['date'] = df_display['date'].dt.strftime('%d %b %Y')
    df_display['Status'] = df['TSS_mean'].apply(lambda x: get_status(x)[0].split(' (IP')[0])
    df_display.columns = ['Tanggal', 'TSS Mean', 'TSS Median', 'P25', 'P75', 'Jumlah Piksel', 'Status']
    st.dataframe(df_display, use_container_width=True, height=300)

# =============================================
# HALAMAN STASIUN ONLIMO
# =============================================
elif selected == "Stasiun ONLIMO":
    st.markdown('<div class="section-header">📡 Data Stasiun ONLIMO Mahakam</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="info-card">
            <div style="color:#4caf50; font-size:12px; margin-bottom:8px">● Online</div>
            <div style="font-weight:600; font-size:16px; color:#e0e6f0; margin-bottom:12px">
                Stasiun Mahakam Samarinda
            </div>
            <div style="font-size:13px; color:#8899aa; line-height:1.8">
                📍 DAS Mahakam, Kalimantan Timur<br>
                🏛️ Pengelola: KLHK / BPPT<br>
                📅 Data terakhir: 11 Juni 2026<br>
                🔄 Update: Harian
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="info-card">
            <div style="font-size:13px; color:#8899aa; line-height:2">
                <div style="display:flex; justify-content:space-between">
                    <span>Amonia</span><span style="color:#ffd600">2.09</span>
                </div>
                <div style="display:flex; justify-content:space-between">
                    <span>BOD</span><span style="color:#ffd600">4.74</span>
                </div>
                <div style="display:flex; justify-content:space-between">
                    <span>COD</span><span style="color:#ffd600">3.14</span>
                </div>
                <div style="display:flex; justify-content:space-between">
                    <span>DO</span><span style="color:#4caf50">0.20</span>
                </div>
                <div style="display:flex; justify-content:space-between">
                    <span>Nitrat</span><span style="color:#f44336">6.20</span>
                </div>
                <div style="display:flex; justify-content:space-between">
                    <span>TSS</span><span style="color:#4caf50">1.18</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.info("💡 Data ONLIMO diinput manual dari onlimo.kemenlh.go.id — update berkala sesuai data terbaru.")

# =============================================
# HALAMAN EARLY WARNING
# =============================================
elif selected == "Early Warning":
    st.markdown('<div class="section-header">🔔 Sistem Early Warning</div>', unsafe_allow_html=True)
    
    # Status saat ini
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("TSS Terkini", f"{latest['tss']} mg/L")
    with col2:
        ip_val = latest['tss'] / 50
        st.metric("Indeks Pencemar", f"{ip_val:.2f}")
    with col3:
        st.metric("Status", latest['status'].split(' (IP')[0])
    
    st.markdown('<div class="section-header" style="margin-top:20px">⚠️ Riwayat Peringatan</div>', unsafe_allow_html=True)
    
    # Generate peringatan dari data historis
    warnings_data = []
    for _, row in df.iterrows():
        status, _ = get_status(row['TSS_mean'])
        if 'Berat' in status or 'Sedang' in status:
            warnings_data.append({
                'Tanggal': row['date'].strftime('%d %b %Y'),
                'TSS (mg/L)': round(row['TSS_mean'], 2),
                'Status': status.split(' (IP')[0],
                'IP': round(row['TSS_mean']/50, 2)
            })
    
    if warnings_data:
        df_warn = pd.DataFrame(warnings_data)
        st.dataframe(df_warn, use_container_width=True, height=300)
    else:
        st.success("✅ Tidak ada peringatan dalam periode historis")

# =============================================
# HALAMAN PREDIKSI
# =============================================
elif selected == "Prediksi":
    st.markdown('<div class="section-header">🔮 Prediksi TSS 30 Hari ke Depan</div>', unsafe_allow_html=True)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'].tail(20), y=df['TSS_mean'].tail(20),
        mode='lines+markers',
        name='TSS Aktual (20 data terakhir)',
        line=dict(color='#0277bd', width=2),
    ))
    fig.add_trace(go.Scatter(
        x=forecast['date'], y=forecast['TSS_predicted'],
        mode='lines+markers',
        name='Prediksi TSS',
        line=dict(color='#ffd600', width=2, dash='dash'),
        marker=dict(size=4)
    ))
    fig.add_hline(y=50, line_dash='dot', line_color='#4caf50',
                  annotation_text='Baku Mutu (50 mg/L)')
    fig.update_layout(
        height=400,
        paper_bgcolor='#0d1b2a',
        plot_bgcolor='#0d1b2a',
        font=dict(color='#8899aa'),
        xaxis=dict(gridcolor='#e0e4e8'),
        yaxis=dict(gridcolor='#e0e4e8', title='TSS (mg/L)'),
        margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabel prediksi
    st.markdown('<div class="section-header">📋 Tabel Prediksi 30 Hari</div>', unsafe_allow_html=True)
    df_pred = forecast.copy()
    df_pred['date'] = df_pred['date'].dt.strftime('%d %b %Y')
    df_pred['TSS_predicted'] = df_pred['TSS_predicted'].round(2)
    df_pred['Status'] = df_pred['TSS_predicted'].apply(
        lambda x: get_status(x)[0].split(' (IP')[0]
    )
    df_pred['IP'] = (df_pred['TSS_predicted'] / 50).round(2)
    df_pred = df_pred.rename(columns={
        'date': 'Tanggal',
        'TSS_predicted': 'TSS Prediksi (mg/L)'
    })[['Tanggal', 'TSS Prediksi (mg/L)', 'IP', 'Status']]
    st.dataframe(df_pred, use_container_width=True, height=400)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#556677; font-size:11px">
    Data: Sentinel-2 SR via Google Earth Engine | 
    Model: Budhiman (2004) | 
    Prediksi: Exponential Smoothing | 
    Ground Truth: ONLIMO KLHK
</div>
""", unsafe_allow_html=True)