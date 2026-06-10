import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import time

# Page configuration - Premium UI setting
st.set_page_config(
    page_title="Smart Bin Live Dashboard",
    page_icon="🗑️",
    layout="wide"
)

# File path for reading simulated logs
CSV_FILE_PATH = "../reports/waste_logs.csv"

st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stAlert {
        font-size: 1.2rem;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🗑️ Smart Waste Management Live Dashboard")
st.subheader("Real-time Bin Level Tracking System | Swachh Smart City Initiative")

st.sidebar.markdown("<h1 style='text-align: center; font-size: 70px; margin-bottom: 0px;'>🚚</h1>", unsafe_allow_html=True)
st.sidebar.markdown("<h3 style='text-align: center; margin-top: 0px;'>Smart City Fleet</h3>", unsafe_allow_html=True)

st.sidebar.header("🔄 Settings & Control")
auto_refresh = st.sidebar.checkbox("Auto Refresh (Every 5 seconds)", value=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Project Details")
st.sidebar.info("""
**Smart Waste Management**
- **Microcontroller:** ESP32 (Simulated)
- **Sensors:** HC-SR04 (Ultrasonic), DHT11 (Temp/Hum)
- **Log System:** CSV Database
- **UI Platform:** Streamlit Web Server
""")

st.sidebar.markdown("---")
st.sidebar.markdown("💻 Developed for Swachh Smart City Mission")

def load_data():
    if os.path.exists(CSV_FILE_PATH):
        try:
            # Read first with pandas default
            df = pd.read_csv(CSV_FILE_PATH)
            if df.empty:
                return pd.DataFrame()
            
            df.columns = df.columns.str.strip()
            
            # Check if the header row actually contains data (like a timestamp or numbers)
            if len(df.columns) > 0:
                first_col = str(df.columns[0])
                if ("-" in first_col and ":" in first_col) or first_col.replace('.', '', 1).isdigit():
                    # Headers are missing! Let's reload the CSV with default headers
                    default_names = ["Timestamp", "Measured Distance (cm)", "Fill Percentage (%)", "Temperature", "Humidity", "Status", "Alert Active"]
                    num_cols = len(df.columns)
                    df = pd.read_csv(CSV_FILE_PATH, header=None, names=default_names[:num_cols])
                    df.columns = df.columns.str.strip()
                
            return df
        except Exception as e:
            st.error(f"Error reading CSV file: {e}")
            return pd.DataFrame()
    else:
        st.warning("⚠️ logs file (waste_logs.csv) upaj nathi thaseli. Pehla main.py run karo!")
        return pd.DataFrame()

# Load the data
df = load_data()

if not df.empty:
    # Dynamically detect columns to prevent KeyError
    fill_col = next((c for c in df.columns if "fill" in c.lower() or "percentage" in c.lower()), None)
    dist_col = next((c for c in df.columns if "dist" in c.lower() or "distance" in c.lower()), None)
    status_col = next((c for c in df.columns if "status" in c.lower()), None)
    alert_col = next((c for c in df.columns if "alert" in c.lower()), None)
    temp_col = next((c for c in df.columns if "temp" in c.lower()), None)
    hum_col = next((c for c in df.columns if "hum" in c.lower() or "humidity" in c.lower()), None)

    # Secure mapping of columns by position if dynamic detection fails or names don't match
    if len(df.columns) >= 7:
        fill_col = fill_col if (fill_col and fill_col in df.columns) else df.columns[2]
        dist_col = dist_col if (dist_col and dist_col in df.columns) else df.columns[1]
        status_col = status_col if (status_col and status_col in df.columns) else df.columns[5]
        alert_col = alert_col if (alert_col and alert_col in df.columns) else df.columns[6]
        temp_col = temp_col if (temp_col and temp_col in df.columns) else df.columns[3]
        hum_col = hum_col if (hum_col and hum_col in df.columns) else df.columns[4]
    else:
        # Fallback for fewer columns
        fill_col = fill_col if (fill_col and fill_col in df.columns) else df.columns[min(2, len(df.columns)-1)]
        dist_col = dist_col if (dist_col and dist_col in df.columns) else df.columns[min(1, len(df.columns)-1)]
        status_col = status_col if (status_col and status_col in df.columns) else df.columns[min(3, len(df.columns)-1)]
        alert_col = alert_col if (alert_col and alert_col in df.columns) else df.columns[min(4, len(df.columns)-1)]
        temp_col = temp_col if (temp_col and temp_col in df.columns) else None
        hum_col = hum_col if (hum_col and hum_col in df.columns) else None

    # Get latest logged reading safely
    latest = df.iloc[-1]
    
    # Extract values safely
    try:
        fill_val = float(latest.get(fill_col, 0.0))
    except:
        fill_val = 0.0

    try:
        dist_val = float(latest.get(dist_col, 0.0))
    except:
        dist_val = 0.0

    try:
        temp_val = float(latest.get(temp_col, 0.0))
    except:
        temp_val = 0.0

    try:
        hum_val = float(latest.get(hum_col, 0.0))
    except:
        hum_val = 0.0

    status = str(latest.get(status_col, "Unknown"))
    alert = str(latest.get(alert_col, "No"))
    
    # ------------------ KPI CARDS ROW 1 ------------------
    st.markdown("### 📊 Live Bin Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🗑️ Current Fill Level",
            value=f"{fill_val:.1f}%",
            delta=f"{fill_val:.1f}% capacity"
        )
    
    with col2:
        st.metric(
            label="📏 Distance to Sensor",
            value=f"{dist_val:.1f} cm"
        )
        
    with col3:
        if "Empty" in status or "Unknown" in status:
            st.success(f"🟢 Status: {status}")
        elif "Half" in status:
            st.warning(f"🟡 Status: {status}")
        else:
            st.error(f"🔴 Status: {status}")
        
    with col4:
        if alert.strip().lower() in ["yes", "true", "active", "1"] or fill_val >= 80.0:
            st.error(f"⚠️ Alert: Active!")
            is_alert_active = True
        else:
            st.info(f"✅ Alert: Normal")
            is_alert_active = False

    # ------------------ KPI CARDS ROW 2 (DHT11 Integration) ------------------
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        st.metric(
            label="🌡️ Ambient Temperature",
            value=f"{temp_val:.1f} °C",
            delta="DHT11 Sensor Data"
        )
        
    with col6:
        st.metric(
            label="💧 Moisture/Humidity",
            value=f"{hum_val:.1f}%",
            delta="Odor Risk Level Indicator"
        )
        
    with col7:
        st.metric(
            label="📝 Total Logs Captured",
            value=f"{len(df)} records"
        )
        
    with col8:
        st.metric(
            label="⏰ Last Updated",
            value=str(latest.get("Timestamp", "N/A")).split(" ")[-1]
        )

    # Critical Alert banner if bin is full
    if is_alert_active or fill_val >= 80.0:
        st.error("🚨 **CRITICAL ALERT:** Kachrapeti 80% thi vadhare bharai gai che! Local municipal truck dispatch karo!")
        
    st.markdown("---")
    chart_col, gauge_col = st.columns([2, 1])
    
    with chart_col:
        st.markdown("### 📈 Real-Time Multi-Sensor Trend")
        
        # Dual line-chart options using Selectbox
        graph_type = st.radio("Select View:", ["Fill Percentage (%) & Sensors", "Temperature & Humidity Trend"], horizontal=True)
        
        if graph_type == "Fill Percentage (%) & Sensors":
            fig = px.line(
                df, 
                x="Timestamp" if "Timestamp" in df.columns else df.columns[0], 
                y=fill_col, 
                title="Fill Percentage over Time (Continuous Scan)",
                markers=True,
                color_discrete_sequence=["#1f77b4"]
            )
            fig.update_layout(yaxis_range=[0, 100], margin=dict(l=20, r=20, t=40, b=20))
        else:
            y_cols = [c for c in [temp_col, hum_col] if c is not None and c in df.columns]
            if y_cols:
                fig = px.line(
                    df,
                    x="Timestamp" if "Timestamp" in df.columns else df.columns[0],
                    y=y_cols,
                    title="Decomposition Risk Analysis (DHT11 Tracking)",
                    markers=True
                )
                fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
            else:
                st.info("Decomposition sensors data not available.")
            
        st.plotly_chart(fig, use_container_width=True)
        
    with gauge_col:
        st.markdown("### 🔋 Live Capacity Gauge")
        
        # Circular gauge chart
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = fill_val,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Capacity Used"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#1f77b4"},
                'steps': [
                    {'range': [0, 50], 'color': "#d4edda"},
                    {'range': [50, 80], 'color': "#fff3cd"},
                    {'range': [80, 100], 'color': "#f8d7da"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 80
                }
            }
        ))
        fig_gauge.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
    st.markdown("---")
    table_head, btn_head = st.columns([3, 1])
    
    with table_head:
        st.markdown("### 📋 Recent Database Logs")
        
    with btn_head:
        # Convert df to csv for downloading
        try:
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Log Report (CSV)",
                data=csv_data,
                file_name="SmartBin_Log_Report.csv",
                mime="text/csv",
                use_container_width=True
            )
        except:
            st.write("Unable to generate report download")

    # Safe styling with fallbacks to avoid pandas styler crash
    try:
        df_styled = df.tail(15).copy()
        if fill_col in df_styled.columns:
            df_styled[fill_col] = pd.to_numeric(df_styled[fill_col], errors='coerce')
        st.dataframe(df_styled.style.highlight_max(axis=0, subset=[fill_col], color="#f8d7da"))
    except:
        st.dataframe(df.tail(15))

else:
    st.info("⌛ Data ni vaat jovai rahi che... Pehla `main.py` chalu karo!")

# Auto-refresh loop
if auto_refresh:
    time.sleep(5)
    st.rerun()