import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(page_title="Architect Dashboard", layout="wide")

# CSS คุมโทน Rich Earth Tone
st.markdown("""
    <style>
    .stApp { background-color: #2C2420; color: #E5D3B3; }
    [data-testid="stMetricValue"] { color: #8B9467 !important; }
    .stDataFrame { border: 1px solid #362C27; border-radius: 10px; }
    h1, h2, h3 { color: #E5D3B3 !important; font-weight: 300; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌿 STOCK ARCHITECT ARCHIVE")

# เชื่อมต่อ Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

try:
    df = conn.read()
    
    # เลือกวันที่จาก Sidebar
    dates = df['date'].unique()
    selected_date = st.sidebar.selectbox("📅 เลือกวันที่วิเคราะห์", sorted(dates, reverse=True))
    
    view_df = df[df['date'] == selected_date]
    
    # แสดงผล Card สวยๆ
    st.subheader(f"Snapshot: {selected_date}")
    cols = st.columns(len(view_df))
    for i, row in enumerate(view_df.to_dict('records')):
        with cols[i]:
            st.metric(label=row['symbol'], value=row['current'], delta=f"{row['upside']}%")
            st.caption(f"Target: {row['target']} ({row['sentiment']})")
            
    st.markdown("---")
    st.dataframe(view_df[['symbol', 'target', 'current', 'upside', 'sentiment']], use_container_width=True)

except:
    st.info("กรุณาตั้งค่า Google Sheets ใน Secrets ก่อนเริ่มใช้งาน")