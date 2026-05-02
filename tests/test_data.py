import pytest
import pandas as pd
from data.loader import clean_data

def test_clean_data_empty():
    assert clean_data([]).empty
    assert clean_data(None).empty

def test_clean_data_valid():
    raw_data = [
        [1622505600000, "30000.0", "31000.0", "29000.0", "30500.0", "100.0", 1622509199999, "3050000.0", 500, "50.0", "1525000.0", "0"],
        [1622509200000, "30500.0", "32000.0", "30000.0", "31500.0", "150.0", 1622512799999, "4725000.0", 750, "75.0", "2362500.0", "0"] # Ignored as last bar
    ]
    df = clean_data(raw_data)
    
    assert not df.empty
    assert len(df) == 1
    
    # Check types
    assert pd.api.types.is_datetime64_any_dtype(df['timestamp'])
    assert pd.api.types.is_numeric_dtype(df['close'])
    
    # Check values
    assert df.iloc[0]['close'] == 30500.0
    assert df.iloc[0]['volume'] == 100.0
