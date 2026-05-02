import numpy as np
import pandas as pd
from scipy.stats import t

def compute_returns(closes):
    """Compute logarithmic returns."""
    return np.diff(np.log(closes))

def estimate_volatility(log_returns, ewma_span=10):
    """Estimate EWMA volatility and variance."""
    if len(log_returns) == 0:
        return 1e-8, 1e-8
    variance_series = pd.Series(log_returns).ewm(span=ewma_span).var()
    current_variance = variance_series.iloc[-1]
    
    if pd.isna(current_variance) or current_variance <= 0:
        current_variance = np.var(log_returns)
        if current_variance <= 0:
            current_variance = 1e-8
    return np.sqrt(current_variance), current_variance

def simulate_gbm(S0, mu, current_vol, current_var, student_t_df=4, num_simulations=10000):
    """Simulate future price paths using Geometric Brownian Motion with Student-t innovations."""
    dt = 1
    innovations = t.rvs(df=student_t_df, size=num_simulations)
    
    if student_t_df > 2:
        std_t = np.sqrt(student_t_df / (student_t_df - 2))
        innovations = innovations / std_t
        
    simulated_returns = (mu - 0.5 * current_var) * dt + current_vol * np.sqrt(dt) * innovations
    return S0 * np.exp(simulated_returns)

def predict_range(paths, current_alpha):
    """Extract lower and upper bounds given an alpha level."""
    lower_percentile = (current_alpha / 2) * 100
    upper_percentile = (1 - current_alpha / 2) * 100
    lower_bound = np.percentile(paths, lower_percentile)
    upper_bound = np.percentile(paths, upper_percentile)
    return float(lower_bound), float(upper_bound)

def backtest(df, target_coverage=0.95, ewma_span=10, student_t_df=4, pid_lr=0.01):
    """Run backtesting and parameter tuning."""
    alpha_target = 1.0 - target_coverage
    current_alpha = alpha_target
    
    results = []
    closes = df['close'].values
    timestamps = df['timestamp'].values
    
    for i in range(50, len(df)):
        hist_closes = closes[:i]
        log_returns = compute_returns(hist_closes)
        current_vol, current_var = estimate_volatility(log_returns, ewma_span)
        
        S0 = hist_closes[-1]
        mu = np.mean(log_returns)
        
        paths = simulate_gbm(S0, mu, current_vol, current_var, student_t_df, num_simulations=10000)
        lower, upper = predict_range(paths, current_alpha)
        
        actual = closes[i]
        ts = timestamps[i]
        
        hit = lower <= actual <= upper
        err_t = 0 if hit else 1
        
        current_alpha = current_alpha + pid_lr * (alpha_target - err_t)
        current_alpha = max(0.001, min(0.5, current_alpha))
        
        results.append({
            'timestamp': pd.to_datetime(ts).isoformat(),
            'predicted_lower': lower,
            'predicted_upper': upper,
            'actual_close': actual,
            'hit': hit,
            'width': upper - lower
        })
        
    return results, current_alpha

def compute_metrics(results, target_alpha=0.05):
    """Compute overall model metrics (coverage, width, Winkler score)."""
    if not results:
        return 0, 0, 0
    
    hits = sum(1 for r in results if r['hit'])
    coverage = hits / len(results)
    avg_width = np.mean([r['width'] for r in results])
    
    winkler_scores = []
    for r in results:
        lower = r['predicted_lower']
        upper = r['predicted_upper']
        actual = r['actual_close']
        width = r['width']
        
        if actual < lower:
            score = width + (2 / target_alpha) * (lower - actual)
        elif actual > upper:
            score = width + (2 / target_alpha) * (actual - upper)
        else:
            score = width
        winkler_scores.append(score)
        
    mean_winkler = np.mean(winkler_scores)
    return coverage, avg_width, mean_winkler
