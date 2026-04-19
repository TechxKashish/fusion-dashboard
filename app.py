import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import json
import base64
from datetime import datetime
from pathlib import Path

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FUSION INTEL",
    page_icon="🛰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;500;600;700&family=Orbitron:wght@400;700;900&display=swap');

  :root {
    --neon-green: #00ff88;
    --neon-blue: #00d4ff;
    --neon-amber: #ffb800;
    --neon-red: #ff3b5c;
    --bg-dark: #050a0f;
    --bg-panel: #0a1520;
    --bg-card: #0d1e2e;
    --border: #1a3a5c;
    --text-dim: #4a7a9b;
  }

  html, body, .stApp {
    background-color: #050a0f !important;
    font-family: 'Rajdhani', sans-serif !important;
    color: #c0d4e8 !important;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #050a0f 0%, #071219 100%) !important;
    border-right: 1px solid #1a3a5c !important;
  }
  [data-testid="stSidebar"] * { color: #c0d4e8 !important; }

  /* Headers */
  h1, h2, h3 { font-family: 'Orbitron', sans-serif !important; }
  h1 { color: #00ff88 !important; letter-spacing: 3px; font-size: 1.5rem !important; }
  h2 { color: #00d4ff !important; letter-spacing: 2px; font-size: 1.1rem !important; }
  h3 { color: #ffb800 !important; letter-spacing: 1px; font-size: 0.95rem !important; }

  /* Metric cards */
  [data-testid="metric-container"] {
    background: #0d1e2e !important;
    border: 1px solid #1a3a5c !important;
    border-left: 3px solid #00ff88 !important;
    border-radius: 4px !important;
    padding: 12px !important;
  }
  [data-testid="stMetricLabel"] { color: #4a7a9b !important; font-family: 'Share Tech Mono' !important; font-size: 0.75rem !important; }
  [data-testid="stMetricValue"] { color: #00ff88 !important; font-family: 'Orbitron' !important; font-size: 1.4rem !important; }
  [data-testid="stMetricDelta"] { font-family: 'Share Tech Mono' !important; }

  /* Inputs and selects */
  .stMultiSelect [data-baseweb="tag"] {
    background: #0d2a1a !important;
    border: 1px solid #00ff88 !important;
    color: #00ff88 !important;
  }
  .stSelectbox select, .stMultiSelect div {
    background: #0a1520 !important;
    border-color: #1a3a5c !important;
    color: #c0d4e8 !important;
  }

  /* Expander */
  .streamlit-expanderHeader {
    background: #0a1520 !important;
    border: 1px solid #1a3a5c !important;
    color: #00d4ff !important;
    font-family: 'Share Tech Mono' !important;
  }

  /* Dataframe */
  [data-testid="stDataFrame"] {
    border: 1px solid #1a3a5c !important;
    background: #0a1520 !important;
  }

  /* Upload area */
  [data-testid="stFileUploadDropzone"] {
    background: #071219 !important;
    border: 1px dashed #1a3a5c !important;
    border-radius: 4px !important;
  }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] { background: #050a0f !important; border-bottom: 1px solid #1a3a5c !important; }
  .stTabs [data-baseweb="tab"] { color: #4a7a9b !important; font-family: 'Share Tech Mono' !important; font-size: 0.8rem !important; }
  .stTabs [aria-selected="true"] { color: #00ff88 !important; border-bottom: 2px solid #00ff88 !important; }

  /* Divider */
  hr { border-color: #1a3a5c !important; }

  /* Status badges */
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 2px;
    font-family: 'Share Tech Mono';
    font-size: 0.7rem;
    letter-spacing: 1px;
    font-weight: 600;
  }
  .badge-osint { background: #001a2e; border: 1px solid #00d4ff; color: #00d4ff; }
  .badge-humint { background: #1a0a00; border: 1px solid #ffb800; color: #ffb800; }
  .badge-imint  { background: #1a000a; border: 1px solid #ff3b5c; color: #ff3b5c; }

  /* Intel card */
  .intel-card {
    background: #0d1e2e;
    border: 1px solid #1a3a5c;
    border-radius: 4px;
    padding: 12px 16px;
    margin-bottom: 8px;
    font-family: 'Rajdhani', sans-serif;
  }
  .intel-card:hover { border-color: #00ff88; transition: border-color 0.2s; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 4px; }
  ::-webkit-scrollbar-track { background: #050a0f; }
  ::-webkit-scrollbar-thumb { background: #1a3a5c; border-radius: 2px; }

  /* Hide streamlit default header */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1rem !important; }

  /* Plotly chart bg fix */
  .js-plotly-plot .plotly .bg { fill: transparent !important; }
</style>
""", unsafe_allow_html=True)


# ─── HELPERS ────────────────────────────────────────────────────────────────────
def encode_image(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except:
        return None

def make_hover_map(df):
    """Build Plotly scatter_mapbox with hover image popups"""
    type_colors = {
        "OSINT": "#00d4ff",
        "HUMINT": "#ffb800",
        "IMINT": "#ff3b5c"
    }
    type_symbols = {
        "OSINT": "circle",
        "HUMINT": "diamond",
        "IMINT": "square"
    }

    fig = go.Figure()

    for intel_type in df['type'].unique():
        mask = df['type'] == intel_type
        subset = df[mask]
        color = type_colors.get(intel_type, "#00ff88")
        symbol = type_symbols.get(intel_type, "circle")

        hover_text = []
        for _, row in subset.iterrows():
            ht = (
                f"<b style='color:{color}'>{row.get('id','N/A')}</b><br>"
                f"<b>Type:</b> {intel_type}<br>"
                f"<b>Source:</b> {row.get('source','N/A')}<br>"
                f"<b>Priority:</b> {row.get('priority','N/A')}<br>"
                f"<b>Status:</b> {row.get('status','N/A')}<br>"
                f"<b>Details:</b> {str(row.get('details',''))[:80]}..."
                if len(str(row.get('details',''))) > 80
                else f"<b style='color:{color}'>{row.get('id','N/A')}</b><br>"
                f"<b>Type:</b> {intel_type}<br>"
                f"<b>Source:</b> {row.get('source','N/A')}<br>"
                f"<b>Priority:</b> {row.get('priority','N/A')}<br>"
                f"<b>Status:</b> {row.get('status','N/A')}<br>"
                f"<b>Details:</b> {row.get('details','N/A')}"
            )
            hover_text.append(ht)

        fig.add_trace(go.Scattermapbox(
            lat=subset['latitude'],
            lon=subset['longitude'],
            mode='markers+text',
            marker=dict(
                size=14,
                color=color,
                opacity=0.9,
                symbol="circle",
            ),
            text=subset['id'],
            textposition="top center",
            textfont=dict(size=9, color=color, family="Share Tech Mono"),
            hovertemplate="%{customdata}<extra></extra>",
            customdata=hover_text,
            name=intel_type,
        ))

    # Pulsing rings (separate trace)
    fig.add_trace(go.Scattermapbox(
        lat=df['latitude'],
        lon=df['longitude'],
        mode='markers',
        marker=dict(size=24, color='rgba(0,255,136,0.08)', opacity=1),
        hoverinfo='skip',
        name='',
        showlegend=False,
    ))

    fig.update_layout(
        mapbox=dict(
            style="carto-darkmatter",
            zoom=3,
            center=dict(
                lat=df['latitude'].mean(),
                lon=df['longitude'].mean()
            ),
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        legend=dict(
            bgcolor='rgba(10,21,32,0.9)',
            bordercolor='#1a3a5c',
            borderwidth=1,
            font=dict(family='Share Tech Mono', color='#c0d4e8', size=11),
            x=0.01, y=0.99,
        ),
        hoverlabel=dict(
            bgcolor='#0d1e2e',
            bordercolor='#00ff88',
            font=dict(family='Rajdhani', color='#c0d4e8', size=13),
        ),
        height=520,
        uirevision='map',
    )
    return fig


def priority_chart(df):
    counts = df.groupby(['type','priority']).size().reset_index(name='count')
    color_map = {"OSINT": "#00d4ff", "HUMINT": "#ffb800", "IMINT": "#ff3b5c"}
    fig = px.bar(counts, x='priority', y='count', color='type',
                 color_discrete_map=color_map, barmode='group',
                 template='plotly_dark')
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(10,21,32,0.6)',
        font=dict(family='Share Tech Mono', color='#c0d4e8', size=11),
        xaxis=dict(gridcolor='#1a3a5c', tickfont=dict(color='#4a7a9b')),
        yaxis=dict(gridcolor='#1a3a5c', tickfont=dict(color='#4a7a9b')),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#c0d4e8')),
        margin=dict(l=10, r=10, t=10, b=10),
        height=240,
    )
    return fig


def type_pie(df):
    counts = df['type'].value_counts().reset_index()
    counts.columns = ['type', 'count']
    color_map = {"OSINT": "#00d4ff", "HUMINT": "#ffb800", "IMINT": "#ff3b5c"}
    fig = go.Figure(go.Pie(
        labels=counts['type'],
        values=counts['count'],
        hole=0.6,
        marker=dict(
            colors=[color_map.get(t, '#888') for t in counts['type']],
            line=dict(color='#050a0f', width=2)
        ),
        textfont=dict(family='Share Tech Mono', color='#c0d4e8', size=11),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Share Tech Mono', color='#c0d4e8'),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#c0d4e8', size=11)),
        margin=dict(l=10, r=10, t=10, b=10),
        height=240,
        showlegend=True,
    )
    return fig


def status_timeline(df):
    if 'timestamp' not in df.columns:
        return None
    try:
        df2 = df.copy()
        df2['timestamp'] = pd.to_datetime(df2['timestamp'])
        daily = df2.groupby([pd.Grouper(key='timestamp', freq='D'), 'type']).size().reset_index(name='count')
        color_map = {"OSINT": "#00d4ff", "HUMINT": "#ffb800", "IMINT": "#ff3b5c"}
        fig = px.line(daily, x='timestamp', y='count', color='type',
                      color_discrete_map=color_map, template='plotly_dark')
        fig.update_traces(line=dict(width=2), mode='lines+markers', marker=dict(size=5))
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(10,21,32,0.6)',
            font=dict(family='Share Tech Mono', color='#c0d4e8', size=11),
            xaxis=dict(gridcolor='#1a3a5c'),
            yaxis=dict(gridcolor='#1a3a5c'),
            legend=dict(bgcolor='rgba(0,0,0,0)'),
            margin=dict(l=10, r=10, t=10, b=10),
            height=200,
        )
        return fig
    except:
        return None


# ─── LOAD DATA ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_default_data():
    csv_path = Path("data.csv")
    if csv_path.exists():
        return pd.read_csv(csv_path)
    # Fallback sample data
    return pd.DataFrame({
        "id": ["OSN-001","OSN-002","HMN-001","HMN-002","IMG-001","IMG-002","IMG-003"],
        "type": ["OSINT","OSINT","HUMINT","HUMINT","IMINT","IMINT","IMINT"],
        "latitude": [28.6139, 19.0760, 12.9716, 22.5726, 23.0225, 26.9124, 17.3850],
        "longitude": [77.2090, 72.8777, 77.5946, 88.3639, 72.5714, 75.7873, 78.4867],
        "priority": ["HIGH","MEDIUM","CRITICAL","HIGH","HIGH","MEDIUM","LOW"],
        "status": ["ACTIVE","ACTIVE","PENDING","VERIFIED","CONFIRMED","ACTIVE","ARCHIVED"],
        "source": ["Twitter/X","NewsAPI","Field Agent A","Field Agent B","SAR-1","SAR-2","UAV-7"],
        "details": [
            "Unusual troop movement reported near northern border checkpoint.",
            "Local media reports infrastructure disruptions in port area.",
            "Asset reports abnormal vehicle convoys at night for 3 consecutive days.",
            "Contact confirms supply chain disruption affecting region.",
            "Satellite confirms 4 new structures at coordinates. Possible staging area.",
            "Thermal imaging shows heat signatures inconsistent with known facilities.",
            "UAV footage shows increased small boat activity near coastal zone.",
        ],
        "image": ["img1.jpg","img2.jpg","img3.jpg","img4.jpg","img5.jpg","img6.jpg","img7.jpg"],
        "timestamp": ["2026-04-15","2026-04-16","2026-04-14","2026-04-17","2026-04-15","2026-04-16","2026-04-18"],
        "confidence": [75, 60, 90, 85, 95, 70, 55],
    })


# ─── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛰 FUSION INTEL")
    st.markdown("<hr style='border-color:#1a3a5c;margin:6px 0 16px;'>", unsafe_allow_html=True)

    st.markdown("### DATA INGESTION")

    # Manual upload
    with st.expander("📁 Upload CSV / JSON", expanded=False):
        uploaded_csv = st.file_uploader("Drop CSV/JSON report", type=["csv","json"], label_visibility="collapsed")

    with st.expander("🛰 Upload Imagery (IMINT)", expanded=False):
        uploaded_imgs = st.file_uploader("Drop JPG/JPEG imagery", type=["jpg","jpeg","png"], accept_multiple_files=True, label_visibility="collapsed")
        if uploaded_imgs:
            for img in uploaded_imgs:
                save_path = Path("images") / img.name
                save_path.parent.mkdir(exist_ok=True)
                with open(save_path, "wb") as f:
                    f.write(img.read())
            st.success(f"✓ {len(uploaded_imgs)} image(s) staged")

    st.markdown("<hr style='border-color:#1a3a5c;margin:10px 0;'>", unsafe_allow_html=True)
    st.markdown("### FILTERS")

    df_raw = load_default_data()
    if uploaded_csv:
        try:
            if uploaded_csv.name.endswith('.json'):
                df_raw = pd.DataFrame(json.load(uploaded_csv))
            else:
                df_raw = pd.read_csv(uploaded_csv)
            st.success("✓ External data loaded")
        except Exception as e:
            st.error(f"Parse error: {e}")

    type_filter = st.multiselect(
        "Intelligence Type",
        options=df_raw['type'].unique().tolist(),
        default=df_raw['type'].unique().tolist(),
    )

    if 'priority' in df_raw.columns:
        priority_filter = st.multiselect(
            "Priority Level",
            options=sorted(df_raw['priority'].unique().tolist()),
            default=df_raw['priority'].unique().tolist(),
        )
    else:
        priority_filter = None

    if 'status' in df_raw.columns:
        status_filter = st.multiselect(
            "Status",
            options=df_raw['status'].unique().tolist(),
            default=df_raw['status'].unique().tolist(),
        )
    else:
        status_filter = None

    st.markdown("<hr style='border-color:#1a3a5c;margin:10px 0;'>", unsafe_allow_html=True)
    st.markdown("### MAP SETTINGS")
    map_zoom = st.slider("Base Zoom Level", 1, 12, 4)
    show_labels = st.toggle("Show Node Labels", value=True)

    st.markdown("<hr style='border-color:#1a3a5c;margin:10px 0;'>", unsafe_allow_html=True)
    now = datetime.now().strftime("%Y-%m-%d  %H:%M")
    st.markdown(f"<p style='font-family:Share Tech Mono;font-size:0.7rem;color:#1a3a5c;'>"
                f"SYS ONLINE · {now}</p>", unsafe_allow_html=True)


# ─── FILTER DATA ────────────────────────────────────────────────────────────────
df = df_raw[df_raw['type'].isin(type_filter)]
if priority_filter and 'priority' in df.columns:
    df = df[df['priority'].isin(priority_filter)]
if status_filter and 'status' in df.columns:
    df = df[df['status'].isin(status_filter)]


# ─── HEADER ─────────────────────────────────────────────────────────────────────
col_title, col_status = st.columns([3, 1])
with col_title:
    st.markdown("# ⬡ MULTI-SOURCE INTELLIGENCE FUSION DASHBOARD")
    st.markdown(
        "<p style='font-family:Share Tech Mono;color:#4a7a9b;font-size:0.8rem;margin-top:-12px;'>"
        "OSINT · HUMINT · IMINT · GEOSPATIAL VISUALIZATION SYSTEM v2.0</p>",
        unsafe_allow_html=True
    )
with col_status:
    st.markdown(
        "<div style='background:#0d1e2e;border:1px solid #1a3a5c;border-left:3px solid #00ff88;"
        "padding:10px 14px;border-radius:3px;font-family:Share Tech Mono;font-size:0.75rem;margin-top:6px;'>"
        "<span style='color:#00ff88;'>● LIVE</span>&nbsp;&nbsp;"
        "<span style='color:#4a7a9b;'>FEEDS ACTIVE</span><br>"
        f"<span style='color:#4a7a9b;'>{len(df)} NODES TRACKED</span>"
        "</div>",
        unsafe_allow_html=True
    )

st.markdown("<hr style='border-color:#1a3a5c;margin:4px 0 12px;'>", unsafe_allow_html=True)


# ─── METRIC ROW ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
total = len(df)
osint_n = len(df[df['type']=='OSINT'])
humint_n = len(df[df['type']=='HUMINT'])
imint_n = len(df[df['type']=='IMINT'])
critical_n = len(df[df['priority']=='CRITICAL']) if 'priority' in df.columns else 0

with c1: st.metric("TOTAL NODES", total)
with c2: st.metric("OSINT", osint_n, delta="SIGNALS")
with c3: st.metric("HUMINT", humint_n, delta="REPORTS")
with c4: st.metric("IMINT", imint_n, delta="IMAGERY")
with c5: st.metric("⚠ CRITICAL", critical_n, delta="HIGH PRIORITY")


# ─── MAIN TABS ──────────────────────────────────────────────────────────────────
tab_map, tab_intel, tab_imagery, tab_analytics, tab_raw = st.tabs([
    "🗺  GEOSPATIAL MAP",
    "📋  INTEL BOARD",
    "📸  IMINT VIEWER",
    "📊  ANALYTICS",
    "🗄  RAW DATA"
])

# ── TAB 1: MAP ──────────────────────────────────────────────────────────────────
with tab_map:
    st.markdown("### OPERATIONAL TERRAIN MAP")
    st.markdown(
        "<p style='font-family:Share Tech Mono;color:#4a7a9b;font-size:0.75rem;margin-top:-10px;'>"
        "HOVER over markers for intel details · SCROLL to zoom · DRAG to pan</p>",
        unsafe_allow_html=True
    )

    if df.empty:
        st.warning("No data matches current filters.")
    elif 'latitude' not in df.columns or 'longitude' not in df.columns:
        st.error("Data missing latitude/longitude columns.")
    else:
        fig_map = make_hover_map(df)
        # Apply zoom from sidebar
        fig_map.update_layout(mapbox=dict(zoom=map_zoom))
        st.plotly_chart(fig_map, use_container_width=True, config={'scrollZoom': True})

        # Selected node detail
        st.markdown("### NODE INSPECTOR")
        col_sel, col_det = st.columns([1, 2])
        with col_sel:
            node_ids = df['id'].tolist()
            selected_id = st.selectbox("Select Node ID", node_ids, label_visibility="collapsed")
        with col_det:
            if selected_id:
                row = df[df['id'] == selected_id].iloc[0]
                type_color = {"OSINT":"#00d4ff","HUMINT":"#ffb800","IMINT":"#ff3b5c"}.get(row.get('type',''), '#888')
                st.markdown(
                    f"<div style='background:#0d1e2e;border:1px solid #1a3a5c;border-left:3px solid {type_color};"
                    f"padding:10px 14px;border-radius:3px;font-family:Rajdhani;'>"
                    f"<span style='font-family:Share Tech Mono;color:{type_color};font-size:0.85rem;'>{row.get('id','')}"
                    f"</span>&nbsp;&nbsp;<span style='color:#4a7a9b;font-size:0.75rem;'>{row.get('type','')} · "
                    f"{row.get('status','')}</span><br>"
                    f"<span style='color:#c0d4e8;font-size:1rem;'>{row.get('details','')}</span><br>"
                    f"<span style='color:#4a7a9b;font-size:0.75rem;font-family:Share Tech Mono;'>"
                    f"LAT {row.get('latitude',0):.4f} · LON {row.get('longitude',0):.4f} · "
                    f"SRC: {row.get('source','N/A')}</span>"
                    f"</div>",
                    unsafe_allow_html=True
                )
                # Show image if IMINT
                if row.get('type') == 'IMINT' and pd.notna(row.get('image','')):
                    img_path = Path("images") / str(row['image'])
                    if img_path.exists():
                        st.image(str(img_path), caption=f"IMINT: {row['image']}", width=300)


# ── TAB 2: INTEL BOARD ──────────────────────────────────────────────────────────
with tab_intel:
    st.markdown("### INTELLIGENCE BRIEFING BOARD")
    pri_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

    # Sort by priority
    df_board = df.copy()
    if 'priority' in df_board.columns:
        df_board['_pri_rank'] = df_board['priority'].map(pri_order).fillna(9)
        df_board = df_board.sort_values('_pri_rank')

    search = st.text_input("🔍 Search intel...", placeholder="Keyword search across all fields...", label_visibility="collapsed")
    if search:
        mask = df_board.apply(lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1)
        df_board = df_board[mask]

    col_a, col_b = st.columns(2)
    for i, (_, row) in enumerate(df_board.iterrows()):
        col = col_a if i % 2 == 0 else col_b
        type_color = {"OSINT":"#00d4ff","HUMINT":"#ffb800","IMINT":"#ff3b5c"}.get(row.get('type',''), '#888')
        pri_color = {"CRITICAL":"#ff3b5c","HIGH":"#ffb800","MEDIUM":"#00d4ff","LOW":"#4a7a9b"}.get(row.get('priority',''), '#888')
        conf = row.get('confidence', 0)
        conf_bar = f"{'█' * int(conf/10)}{'░' * (10 - int(conf/10))}" if conf else ""

        with col:
            st.markdown(
                f"<div style='background:#0d1e2e;border:1px solid #1a3a5c;border-top:2px solid {type_color};"
                f"border-radius:3px;padding:12px 14px;margin-bottom:8px;'>"
                f"<div style='display:flex;justify-content:space-between;margin-bottom:6px;'>"
                f"<span style='font-family:Share Tech Mono;color:{type_color};font-size:0.8rem;'>{row.get('id','')}</span>"
                f"<span style='font-family:Share Tech Mono;color:{pri_color};font-size:0.7rem;'>{row.get('priority','')}</span>"
                f"</div>"
                f"<p style='color:#c0d4e8;font-size:0.95rem;margin:0 0 6px;line-height:1.4;'>"
                f"{row.get('details','')}</p>"
                f"<div style='display:flex;gap:12px;align-items:center;'>"
                f"<span style='font-family:Share Tech Mono;color:#4a7a9b;font-size:0.65rem;'>"
                f"SRC: {row.get('source','N/A')}</span>"
                f"<span style='font-family:Share Tech Mono;color:#4a7a9b;font-size:0.65rem;'>"
                f"STATUS: {row.get('status','N/A')}</span>"
                f"</div>"
                + (f"<div style='margin-top:6px;font-family:Share Tech Mono;font-size:0.65rem;color:#00ff88;'>"
                   f"CONF: {conf_bar} {conf}%</div>" if conf else "")
                + f"</div>",
                unsafe_allow_html=True
            )


# ── TAB 3: IMAGERY VIEWER ────────────────────────────────────────────────────────
with tab_imagery:
    st.markdown("### IMINT IMAGERY VIEWER")

    images_dir = Path("images")
    all_images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.jpeg")) + list(images_dir.glob("*.png"))

    # Also pull from IMINT rows
    imint_df = df[df['type'] == 'IMINT'].copy() if 'type' in df.columns else pd.DataFrame()

    if not all_images and imint_df.empty:
        st.markdown(
            "<div style='background:#0d1e2e;border:1px dashed #1a3a5c;border-radius:4px;"
            "padding:40px;text-align:center;font-family:Share Tech Mono;color:#4a7a9b;font-size:0.8rem;'>"
            "NO IMAGERY LOADED<br><br>Upload JPG/JPEG imagery via sidebar to populate this viewer."
            "</div>", unsafe_allow_html=True
        )
    else:
        # Grid layout
        cols_per_row = 3
        images_to_show = []

        # Gather images referenced in data
        for _, row in imint_df.iterrows():
            img_file = row.get('image','')
            if img_file:
                img_path = images_dir / str(img_file)
                if img_path.exists():
                    images_to_show.append((img_path, row))

        # Also show any extra uploaded images
        referenced = {r.get('image','') for _, r in imint_df.iterrows()}
        for img_path in all_images:
            if img_path.name not in referenced:
                images_to_show.append((img_path, None))

        if images_to_show:
            rows_needed = (len(images_to_show) + cols_per_row - 1) // cols_per_row
            for row_i in range(rows_needed):
                cols = st.columns(cols_per_row)
                for col_i in range(cols_per_row):
                    idx = row_i * cols_per_row + col_i
                    if idx < len(images_to_show):
                        img_path, meta_row = images_to_show[idx]
                        with cols[col_i]:
                            st.image(str(img_path), use_container_width=True)
                            caption = img_path.name
                            if meta_row is not None:
                                pri = meta_row.get('priority','')
                                pri_c = {"CRITICAL":"#ff3b5c","HIGH":"#ffb800","MEDIUM":"#00d4ff"}.get(pri,'#4a7a9b')
                                st.markdown(
                                    f"<div style='background:#0d1e2e;border:1px solid #1a3a5c;"
                                    f"padding:6px 8px;border-radius:2px;margin-top:-6px;'>"
                                    f"<span style='font-family:Share Tech Mono;color:#00d4ff;font-size:0.7rem;'>"
                                    f"{meta_row.get('id','')}</span>&nbsp;"
                                    f"<span style='font-family:Share Tech Mono;color:{pri_c};font-size:0.65rem;'>"
                                    f"{pri}</span><br>"
                                    f"<span style='font-family:Share Tech Mono;color:#4a7a9b;font-size:0.65rem;'>"
                                    f"LAT {meta_row.get('latitude',0):.3f} LON {meta_row.get('longitude',0):.3f}"
                                    f"</span></div>",
                                    unsafe_allow_html=True
                                )
                            else:
                                st.caption(caption)
        else:
            st.info("Images found in folder but none linked to IMINT data rows.")


# ── TAB 4: ANALYTICS ────────────────────────────────────────────────────────────
with tab_analytics:
    st.markdown("### INTELLIGENCE ANALYTICS")

    if df.empty:
        st.warning("No data to analyze.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### DISTRIBUTION BY TYPE")
            st.plotly_chart(type_pie(df), use_container_width=True)
        with c2:
            st.markdown("#### PRIORITY BREAKDOWN")
            st.plotly_chart(priority_chart(df), use_container_width=True)

        # Timeline
        tl = status_timeline(df)
        if tl:
            st.markdown("#### TEMPORAL ACTIVITY")
            st.plotly_chart(tl, use_container_width=True)

        # Confidence heatmap
        if 'confidence' in df.columns and 'type' in df.columns and 'priority' in df.columns:
            st.markdown("#### CONFIDENCE × PRIORITY MATRIX")
            pivot = df.pivot_table(values='confidence', index='priority', columns='type', aggfunc='mean')
            fig_heat = go.Figure(go.Heatmap(
                z=pivot.values,
                x=pivot.columns.tolist(),
                y=pivot.index.tolist(),
                colorscale=[[0,'#050a0f'],[0.5,'#0d4a6e'],[1,'#00ff88']],
                text=[[f"{v:.0f}%" if not pd.isna(v) else "N/A" for v in row] for row in pivot.values],
                texttemplate="%{text}",
                textfont=dict(family="Share Tech Mono", size=12, color="#c0d4e8"),
                showscale=True,
                colorbar=dict(tickfont=dict(color='#c0d4e8'), bgcolor='#050a0f'),
            ))
            fig_heat.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(10,21,32,0.6)',
                font=dict(family='Share Tech Mono', color='#c0d4e8', size=11),
                xaxis=dict(gridcolor='#1a3a5c'),
                yaxis=dict(gridcolor='#1a3a5c'),
                margin=dict(l=10, r=10, t=10, b=10),
                height=220,
            )
            st.plotly_chart(fig_heat, use_container_width=True)


# ── TAB 5: RAW DATA ─────────────────────────────────────────────────────────────
with tab_raw:
    st.markdown("### RAW INTELLIGENCE RECORDS")

    cols_display = [c for c in ['id','type','priority','status','latitude','longitude','source','timestamp','confidence'] if c in df.columns]
    st.dataframe(
        df[cols_display].reset_index(drop=True),
        use_container_width=True,
        height=400,
    )

    # Export
    csv_export = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="⬇ EXPORT FILTERED DATA (CSV)",
        data=csv_export,
        file_name=f"fusion_intel_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
    )
