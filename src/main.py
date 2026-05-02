import streamlit as st
import numpy as np
import pandas as pd
from datetime import timezone

from data.loader import fetch_data, clean_data
from models.forecaster import (
    compute_returns, estimate_volatility, simulate_gbm, predict_range, backtest, compute_metrics
)
from utils.persistence import load_predictions, save_predictions, update_actuals
from ui.components import (
    build_header, build_controls, build_metrics, build_prediction_panel, build_ledger
)
from ui.charts import build_chart

# --------------------------
# APP RENDERING
# --------------------------
@st.cache_data(ttl=300)
def cached_data_pipeline():
    raw_data = fetch_data(limit=500)
    df = clean_data(raw_data)
    if df.empty:
        return df, [], 0.05
        
    results, final_alpha = backtest(df)
    return df, results, final_alpha

def render_dashboard():
    st.set_page_config(page_title="BTC Forecast", layout="wide", initial_sidebar_state="expanded")
    
    build_header()
    chart_type, num_sims = build_controls()
    
    df, bt_results, final_alpha = cached_data_pipeline()
    if df.empty:
        st.error("Failed to load data. Please refresh.")
        return
        
    coverage, avg_width, mean_winkler = compute_metrics(bt_results)
    
    closes = df['close'].values
    log_returns = compute_returns(closes)
    current_vol, current_var = estimate_volatility(log_returns, ewma_span=10)
    S0 = closes[-1]
    mu = np.mean(log_returns)
    
    paths = simulate_gbm(S0, mu, current_vol, current_var, student_t_df=4, num_simulations=num_sims)
    live_lower, live_upper = predict_range(paths, final_alpha)
    
    next_ts = df['timestamp'].iloc[-1] + pd.Timedelta(hours=1)
    
    records = load_predictions()
    records, updated = update_actuals(records, df)
    
    new_record = {
        'timestamp': next_ts.isoformat(),
        'predicted_lower': float(live_lower),
        'predicted_upper': float(live_upper),
        'actual_close': None,
        'hit': None,
        'width': float(live_upper - live_lower)
    }
    
    if not records or records[-1]['timestamp'] != new_record['timestamp']:
        records.append(new_record)
        updated = True
        
    if updated:
        save_predictions(records)
        
    build_metrics(coverage, avg_width, mean_winkler, S0, current_vol)
    build_prediction_panel(live_lower, live_upper, next_ts, S0, records)
    
    st.markdown("### Price Action")
    fig = build_chart(df, live_lower, live_upper, next_ts, chart_type)
    st.plotly_chart(fig, use_container_width=True)
    
    build_ledger(records)

if __name__ == "__main__":
    render_dashboard()
