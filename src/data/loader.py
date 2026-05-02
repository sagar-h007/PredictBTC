import requests
import pandas as pd
import streamlit as st
from config.settings import BINANCE_API_URL

def fetch_data(symbol='BTCUSDT', interval='1h', limit=720):
    """
    Fetch historical klines from Binance API.
    """
    params = {'symbol': symbol, 'interval': interval, 'limit': limit + 1}
    try:
        response = requests.get(BINANCE_API_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return []

def clean_data(raw_data):
    """
    Clean raw kline data into a formatted DataFrame.
    """
    if not raw_data:
        return pd.DataFrame()
        
    raw_data = raw_data[:-1]
    
    df = pd.DataFrame(raw_data, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    
    numeric_cols = ['open', 'high', 'low', 'close', 'volume']
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors='coerce')
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms', utc=True)
    
    df = df.dropna()
    df = df.sort_values('timestamp').reset_index(drop=True)
    return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
