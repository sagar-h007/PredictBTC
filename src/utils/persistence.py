import os
import json
import pandas as pd
from config.settings import PREDICTIONS_FILE

def load_predictions():
    """Load predictions from JSON."""
    if not os.path.exists(PREDICTIONS_FILE):
        return []
    try:
        with open(PREDICTIONS_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def save_predictions(records):
    """Save predictions to JSON."""
    unique_records = {r['timestamp']: r for r in records}
    sorted_records = sorted(list(unique_records.values()), key=lambda x: x['timestamp'])
    with open(PREDICTIONS_FILE, 'w') as f:
        json.dump(sorted_records, f, indent=4)

def update_actuals(records, current_df):
    """Update actual close prices for past predictions."""
    updated = False
    for r in records:
        if r.get('actual_close') is None:
            ts = pd.to_datetime(r['timestamp'])
            match = current_df[current_df['timestamp'] == ts]
            if not match.empty:
                r['actual_close'] = float(match.iloc[0]['close'])
                lower = r['predicted_lower']
                upper = r['predicted_upper']
                actual = r['actual_close']
                r['hit'] = bool(lower <= actual <= upper)
                updated = True
    return records, updated
