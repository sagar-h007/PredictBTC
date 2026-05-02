import plotly.graph_objects as go

def prepare_chart_data(df):
    """ONLY pass the last 50 bars to reduce plotly payload to the absolute minimum."""
    return df.iloc[-50:].copy()

def build_price_trace(last_50, chart_type):
    """Uses marker size array to highlight ONLY the last point without an extra trace."""
    marker_sizes = [0] * (len(last_50) - 1) + [8]
    
    if "Line" in chart_type:
        return go.Scatter(
            x=last_50['timestamp'], 
            y=last_50['close'],
            mode='lines+markers', 
            name='BTCUSDT', 
            line=dict(color='#E0E0E0', width=2),
            marker=dict(size=marker_sizes, color='cyan')
        )
    else:
        return go.Candlestick(
            x=last_50['timestamp'],
            open=last_50['open'], high=last_50['high'],
            low=last_50['low'], close=last_50['close'],
            name='BTCUSDT',
            increasing_line_color='#26a69a', decreasing_line_color='#ef5350'
        )

def build_prediction_band(last_50, live_lower, live_upper, live_ts):
    """Anchor to the exact last close to create a visually clean projection zone."""
    x_ribbon = [last_50['timestamp'].iloc[-1], live_ts]
    y_upper = [last_50['close'].iloc[-1], live_upper]
    y_lower = [last_50['close'].iloc[-1], live_lower]
    
    upper_trace = go.Scatter(
        x=x_ribbon, y=y_upper, mode='lines', 
        line=dict(width=0), showlegend=False, hoverinfo='skip'
    )
    
    lower_trace = go.Scatter(
        x=x_ribbon, y=y_lower, mode='lines', line=dict(width=0),
        fill='tonexty', fillcolor='rgba(0, 200, 255, 0.15)', # Soft translucent glow
        name='Next Hr 95% Interval', hoverinfo='skip'
    )
    return upper_trace, lower_trace

def build_chart(df, live_lower, live_upper, live_ts, chart_type):
    """Build the final Plotly chart."""
    last_50 = prepare_chart_data(df)
    
    fig = go.Figure()
    
    # 1. Price Trace (with integrated last-point marker)
    fig.add_trace(build_price_trace(last_50, chart_type))
    
    # 2 & 3. Prediction Band Traces
    upper_trace, lower_trace = build_prediction_band(last_50, live_lower, live_upper, live_ts)
    fig.add_trace(upper_trace)
    fig.add_trace(lower_trace)

    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        height=350, # Slightly more compressed for higher information density
        template='plotly_dark',
        xaxis_rangeslider_visible=False,
        hovermode="closest", # Replaced x unified for lighter rendering
        showlegend=False, # Removed cluttered legend
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    return fig
