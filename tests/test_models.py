import pytest
import numpy as np
from models.forecaster import compute_returns, estimate_volatility, simulate_gbm

def test_compute_returns():
    closes = np.array([100, 105, 102])
    returns = compute_returns(closes)
    
    assert len(returns) == 2
    assert np.isclose(returns[0], np.log(105/100))
    assert np.isclose(returns[1], np.log(102/105))

def test_estimate_volatility():
    returns = np.random.normal(0, 0.02, 100)
    vol, var = estimate_volatility(returns)
    
    assert vol > 0
    assert var > 0
    assert np.isclose(vol, np.sqrt(var))

def test_simulate_gbm():
    S0 = 30000
    mu = 0.001
    current_vol = 0.02
    current_var = current_vol ** 2
    
    paths = simulate_gbm(S0, mu, current_vol, current_var, num_simulations=1000)
    
    assert len(paths) == 1000
    assert all(p > 0 for p in paths)
