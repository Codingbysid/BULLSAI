# AI Investment Assistant & Portfolio Analyzer

A modern AI-driven investment analysis platform that integrates multiple data sources, advanced machine learning models, and robust security. The system provides intelligent investment recommendations and portfolio analysis, but does not execute trades.

## Features

### Multi-Source Data Integration
- **CSV Datasets**: Historical and recent stock data
- **Yahoo Finance & Alpha Vantage**: Real-time and fallback market data
- **News API**: News and sentiment data
- **FactSet (optional)**: Institutional-grade data

### AI Models & Ensemble
- **Reinforcement Learning Agent**: PPO-based trading strategy
- **Quantitative Model**: Technical/statistical analysis
- **Mathematical Model**: Advanced market regime detection
- **Sentiment Model**: News, social, analyst, and FactSet sentiment
- **Event Model**: Market event impact
- **Kaggle Ensemble**: Machine learning ensemble (80-85% accuracy, conservatively estimated)
- **Decision Model**: Weighted ensemble of all models for final recommendations

### Portfolio Management
- Real-time tracking, analytics, risk, and optimization

### Investment Recommendations
- AI-generated buy/sell/hold (analysis only)
- Confidence scoring, risk, and reasoning
- Portfolio insights and educational feedback

### Web Platform
- **Frontend**: Next.js (TypeScript, Tailwind CSS)
- **Backend**: Flask API
- **Live Updates**: Real-time data and portfolio
- **Responsive**: Desktop and mobile

## Project Structure

```
InvestmentandTrading_bot_working/
├── data/                  # Portfolio, profiles, recommendations
├── Datasets/              # CSV and Excel stock data
├── Python_RL/             # Core AI, models, pipelines
│   ├── models/            # All model code (RL, ensemble, etc.)
│   ├── enhanced_data_pipeline.py
│   ├── enhanced_trading_system.py
│   └── ...
├── trading-platform/
│   ├── backend/           # Flask API, sync data pipeline
│   └── frontend/          # Next.js web app
├── utils/                 # Security, logging, API key, etc.
├── requirements.txt       # Python dependencies
└── ...
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+

### 1. Clone and Setup
```bash
git clone <repository-url>
cd InvestmentandTrading_bot_working
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Frontend Dependencies
```bash
cd trading-platform/frontend
npm install
cd ../..
```

### 4. Environment Configuration
Create a `.env` file in the root directory:
```env
# API Keys
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
NEWS_API_KEY=your_news_api_key
GEMINI_API_KEY=your_gemini_api_key
# FactSet (Optional)
FACTSET_USERNAME=your_factset_username
FACTSET_CLIENT_ID=your_factset_client_id
FACTSET_JWK_KID=your_factset_jwk_kid
# Database
SQLITE_DATABASE_PATH=data/trading_assistant.db
```

## Quick Start

### Option 1: Complete Platform
```bash
./start_website.sh
```

### Option 2: Individual Components
```bash
# Start Flask backend
cd trading-platform/backend
python app.py
# Start Next.js frontend (in another terminal)
cd trading-platform/frontend
npm run dev
```

### Option 3: Test Data Sources
```bash
python Python_RL/test_data_sources.py
```

### Option 4: Run Backtesting
```bash
python Python_RL/backtester.py
```

## Web Interface

- **Dashboard**: http://localhost:3000/dashboard
- **Portfolio**: http://localhost:3000/dashboard/portfolio
- **AI Analysis**: http://localhost:3000/dashboard/algorithm
- **Setup**: http://localhost:3000/dashboard/setup

## API Endpoints (Backend)

- `/api/health` — Health check
- `/api/stocks/<ticker>/data` — Historical data
- `/api/stocks/<ticker>/quote` — Real-time quote
- `/api/recommendations/generate` — Generate recommendations
- `/api/portfolio/<user_id>` — Portfolio data
- `/api/analysis/<ticker>` — Stock analysis

## Data Sources

- **CSV**: AAPL.csv, stocks.csv, etc.
- **Yahoo Finance**: Real-time
- **Alpha Vantage**: Fallback
- **News API**: News sentiment
- **FactSet**: Optional institutional data

## AI Models (see MODELS.md for details)

- **Reinforcement Learning (PPO)**
- **Quantitative (Technical/Statistical)**
- **Mathematical (Regime/Trend)**
- **Sentiment (News, Social, Analyst, FactSet)**
- **Event (Market events)**
- **Kaggle Ensemble (80-85% accuracy, conservative)**
- **Decision Model (Weighted ensemble)**

## Security & Data Pipelines (see SECURITY_AND_PIPELINES.md)

- Input validation, rate limiting, monitoring
- API key management, circuit breakers
- Data pipelines: ingestion, feature engineering, model integration

## Testing & Backtesting

- `python Python_RL/test_data_sources.py` — Data source test
- `python Python_RL/backtester.py` — Backtesting

## Deployment

- Backend: Flask (dev: 5001)
- Frontend: Next.js (dev: 3000)
- Production: Use Gunicorn, static frontend build, configure env vars

## License

MIT License. See LICENSE file.

## Disclaimer

This platform is for research and educational use only. No trades are executed. Model performance is conservatively estimated. Always test thoroughly before using with real money.
