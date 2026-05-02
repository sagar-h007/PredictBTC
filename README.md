# BTC Probabilistic Forecaster

A production-ready Streamlit dashboard for predicting Bitcoin (BTC) price movements using Geometric Brownian Motion (GBM) and Student-t distribution.

## Features

- **Live Data Ingestion**: Fetches historical klines from Binance API automatically.
- **Probabilistic Forecasting**: Uses Geometric Brownian Motion modeled with a Student-t distribution for robust predictions.
- **Adaptive Backtesting**: Employs a PID controller to dynamically adjust the alpha level to hit a 95% target coverage rate.
- **Interactive UI**: High-performance Plotly charts and live status tracking via Streamlit.
- **Data Persistence**: Local JSON ledger storing historical prediction results.

## Tech Stack

- **Python 3.9+**
- **Streamlit** (UI Framework)
- **Pandas & NumPy** (Data processing)
- **SciPy** (Statistical models)
- **Plotly** (Charting)
- **Pytest** (Testing)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/BTC-perdictor.git
   cd BTC-perdictor
   ```

2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install dependencies:
   ```bash
   make install
   ```

4. Configure environment:
   ```bash
   cp .env.example .env
   ```

## Usage

Start the dashboard:
```bash
make start
```
This will launch the application and open it in your default web browser (typically at `http://localhost:8501`).

## Testing

Run the test suite using `pytest`:
```bash
make test
```

## Contributing

Contributions are welcome! Please read the [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct, and the process for submitting pull requests to us.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
