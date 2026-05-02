import streamlit as st
import pandas as pd
from datetime import datetime, timezone

def build_header():
    """Render the dashboard header."""
    st.markdown("<h1 style='text-align: center;'>Bitcoin Probabilistic Forecaster</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Powered by Geometric Brownian Motion & Student-t Distribution</p>", unsafe_allow_html=True)
    st.divider()

def build_controls():
    """Render the sidebar controls."""
    st.sidebar.header("Dashboard Controls")
    chart_type = st.sidebar.radio("Chart Type", ["Line (Fast)", "Candlestick (Detailed)"])
    num_sims = st.sidebar.slider("Number of Simulations", min_value=1000, max_value=20000, value=10000, step=1000)
    return chart_type, num_sims

def get_volatility_label(current_vol):
    """Helper to classify volatility."""
    if current_vol < 0.005:
        return "Low"
    elif current_vol < 0.015:
        return "Medium"
    else:
        return "High"

def build_metrics(coverage, avg_width, mean_winkler, S0, current_vol):
    """Render model performance metrics."""
    st.markdown("### Model Performance & State")
    
    vol_label = get_volatility_label(current_vol)
    vol_color = "#26a69a" if vol_label == "Low" else "orange" if vol_label == "Medium" else "#ef5350"
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Coverage Target ≈ 0.95", f"{coverage:.2%}")
    with c2:
        st.metric("Avg Interval Width", f"${avg_width:,.0f}")
    with c3:
        st.metric("Mean Winkler Score", f"{mean_winkler:,.0f}")
    with c4:
        st.markdown(f"**Current Volatility**<br><span style='color: {vol_color}; font-size: 1.5rem; font-weight: bold;'>{vol_label}</span>", unsafe_allow_html=True)

def build_prediction_panel(live_lower, live_upper, next_ts, S0, records):
    """Render the live prediction overview."""
    st.divider()
    st.markdown("### Live Prediction")
    
    now_utc = datetime.now(timezone.utc)
    time_diff = next_ts - now_utc
    minutes_left = max(0, int(time_diff.total_seconds() // 60))
    
    width_pct = ((live_upper - live_lower) / S0) * 100
    status_badge = "🟢 Active" if minutes_left > 0 else "🔵 Processing Next"
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"**Status**<br><span style='font-size: 1.2rem;'>{status_badge}</span>", unsafe_allow_html=True)
    with c2:
        st.metric("Target Close (UTC)", next_ts.strftime('%H:%M'))
    with c3:
        st.metric("Time Remaining", f"{minutes_left} mins")
    with c4:
        st.metric("Confidence Width (%)", f"{width_pct:.2f}%")
        
    st.markdown(f"<h2 style='text-align: center; margin: 30px 0; color: #00b0f6;'>95% Range: ${live_lower:,.0f} — ${live_upper:,.0f}</h2>", unsafe_allow_html=True)
    
    if records and len(records) > 1:
        last = records[-2]
        if last.get('actual_close') is not None:
            st.markdown("<hr style='border: 1px dashed gray;'>", unsafe_allow_html=True)
            st.markdown("#### Last Hourly Result")
            hit_str = "✅ HIT" if last['hit'] else "❌ MISS"
            hit_color = "#26a69a" if last['hit'] else "#ef5350"
            st.markdown(
                f"<span style='font-size: 1.1rem;'>"
                f"Predicted Range: <b>${last['predicted_lower']:,.0f} - ${last['predicted_upper']:,.0f}</b> | "
                f"Actual: <b>${last['actual_close']:,.0f}</b> | "
                f"<span style='color:{hit_color}; font-weight:bold;'>{hit_str}</span></span>", 
                unsafe_allow_html=True
            )

def style_ledger(val):
    """Helper to style hit/miss rows."""
    if val is True:
        return 'background-color: rgba(38, 166, 154, 0.2); color: #26a69a;'
    elif val is False:
        return 'background-color: rgba(239, 83, 80, 0.2); color: #ef5350;'
    return ''

def build_ledger(records):
    """Render historical predictions ledger."""
    st.divider()
    st.markdown("### Historical Ledger")
    
    if not records:
        st.write("No predictions logged yet.")
        return
        
    df_ledger = pd.DataFrame(records).sort_values('timestamp', ascending=False)
    
    display_df = df_ledger.copy()
    display_df['predicted_lower'] = display_df['predicted_lower'].map('${:,.0f}'.format)
    display_df['predicted_upper'] = display_df['predicted_upper'].map('${:,.0f}'.format)
    
    display_df['actual_close'] = display_df['actual_close'].apply(
        lambda x: f"${x:,.0f}" if pd.notna(x) else "Pending"
    )
    display_df['width'] = display_df['width'].map('${:,.0f}'.format)
    display_df['timestamp'] = pd.to_datetime(display_df['timestamp'], format='ISO8601', utc=True).dt.strftime('%Y-%m-%d %H:%M')
    
    styled_df = display_df.style.map(style_ledger, subset=['hit'])
    st.dataframe(styled_df, use_container_width=True, hide_index=True)
