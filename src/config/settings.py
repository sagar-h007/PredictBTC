"""
Project configuration and constants.
"""
import os

# API Settings
BINANCE_API_URL = "https://data-api.binance.vision/api/v3/klines"
DEFAULT_SYMBOL = "BTCUSDT"
DEFAULT_INTERVAL = "1h"
DEFAULT_LIMIT = 720

# Model Parameters
TARGET_COVERAGE = 0.95
DEFAULT_STUDENT_T_DF = 4
DEFAULT_EWMA_SPAN = 10
NUM_SIMULATIONS = 10000

# Persistence Settings
PREDICTIONS_FILE = os.getenv("PREDICTIONS_FILE", "predictions.json")
