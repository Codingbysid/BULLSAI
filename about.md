### BullsAI — About

BullsAI is an AI-driven trading assistant focused on US equities. It combines reinforcement learning, quantitative/statistical analysis, mathematical models, and hybrid NLP sentiment to produce real-time, explainable recommendations, portfolio analysis, and optimization.

## What it does (at a glance)
- **Real-time stock recommendations**: Ensemble of RL + quantitative + mathematical + sentiment + event models, with optional Kaggle ensemble integration.
- **Portfolio analysis and optimization**: Position sizing, risk scoring, and action breakdowns.
- **Frontend dashboard**: Next.js app for login, portfolio view, algorithm insights, and setup.
- **Backend API**: Flask endpoints exposing recommendations, batch analysis, portfolio analytics, health, and metrics.
- **Security and monitoring**: Security middleware (auth, rate limiting, validation) and Prometheus-based metrics.

## Accuracy summary
- **Directional accuracy (recent backtests/offline validation)**: ~75% across the project’s five main focus tickers: **NVDA, AAPL, MSFT, GOOGL, AMZN**. Results can vary with market regimes, data vendors, and training windows.

## How it works (end-to-end flow)
1. **Request** from the frontend hits the API (e.g., `/api/portfolio/recommendation`).
2. **Data gathering**: Market data (yfinance and/or `utils.data_source_manager`), recent news (mock or provider), technicals, fundamentals, and macro features.
3. **Feature engineering**: `FeatureEngineeringPipeline` standardizes inputs and fuses outputs from other models.
4. **Model ensemble**:
   - RL ensemble (PPO actor–critic models) votes/weights on actions.
   - Quantitative/technical, mathematical/statistical, sentiment, and event models analyze in parallel.
   - Optional Kaggle ensemble (when available) contributes a high-weight vote.
5. **DecisionModel** fuses recommendations using weights, applies user profile personalization, and computes risk.
6. **Response**: JSON with action (BUY/SELL/HOLD variants), confidence, rationale, targets/stops, and metrics.

## Key architecture components
- **Frontend**: Next.js app (`trading-platform/frontend/`) with pages under `src/app`, shared UI components, and security utilities.
- **Backend API**: Flask application (`trading-platform/backend/`), primary endpoints in `portfolio_recommendation_api.py`, with security and monitoring.
- **Core AI system**: `Python_RL/enhanced_trading_system.py` orchestrates data, NLP sentiment, RL, and other models to produce a final `TradingRecommendation`.
- **Reinforcement Learning**: `Python_RL/models/enhanced_rl_agent.py` defines PPO actor–critic networks, ensemble logic, and a rich feature pipeline.
- **Training**: `Python_RL/enhanced_rl_training_pipeline.py` loads historical data (e.g., AAPL), engineers features, and trains/validates the RL ensemble.
- **Utilities/Integrations**: `utils/` includes Supabase service, caching, security, logging, time/calendar, data standardization, and feature engineering.
- **Validation/Tests**: `validation/` contains backtest utilities; `tests/` contains unit, integration, and e2e test suites.

## Backend API overview
- `trading-platform/backend/portfolio_recommendation_api.py`
  - **POST `/api/portfolio/recommendation`**: Single-ticker recommendation with confidence, risk, targets, and reasoning.
  - **POST `/api/portfolio/batch-recommendations`**: Multi-ticker batch recommendation (up to 10 tickers).
  - **POST `/api/portfolio/analysis`**: Portfolio-level analysis with action breakdown and risk summary.
  - **POST `/api/portfolio/optimize`**: Portfolio optimization suggestions (risk reduction, opportunities, diversification).
  - **GET `/api/system/status`**: System capabilities, supported tickers, and endpoint list.
- `trading-platform/backend/security_middleware.py`
  - **Auth and validation**: JWT/Supabase validation, API key handling, request size checks, and input sanitization.
  - **Rate limiting**: Redis-backed per-minute/hour limits with graceful backoff.
  - **Audit logging and headers**: Security events plus CSP/HSTS/XSS headers.
- `trading-platform/backend/monitoring.py`
  - **Prometheus metrics**: Requests, durations, active connections, model accuracy, trade counts, API errors.
  - **Health**: `/metrics`, `/health` (Redis, SQLite, API key checks).

## Core AI and data modules
- `Python_RL/enhanced_trading_system.py`
  - Orchestrates: `NewsAPIClient`, `HybridNLPModel`, `DecisionModel`, RL ensemble, mathematical and quantitative models.
  - Main method: `generate_recommendation(ticker, user_profile)` builds data, runs models, and returns a typed `TradingRecommendation`.
- `Python_RL/models/enhanced_rl_agent.py`
  - **RLConfig, PPOAgent, EnsembleRLAgent**: PPO actor/critic networks, enhanced backprop (gradient clipping, schedules), ensemble voting/weighting, uncertainty.
  - **FeatureEngineeringPipeline**: Integrates technical, valuation, macro, sentiment, fundamentals, regime, and cross-model features; normalization utilities.
- `Python_RL/enhanced_rl_training_pipeline.py`
  - Loads AAPL CSV, computes indicators (RSI/MACD/SMAs/volatility), creates targets, trains the ensemble, saves `models/enhanced_rl_best*`.
- `Python_RL/models/decision_model.py`
  - Fuses outputs from RL, quantitative, mathematical, sentiment, event, and optional **Kaggle ensemble** (weighted highest when present).
  - Personalizes by risk tolerance and investment goal; persists recommendations and feedback via `RecommendationsDB`.
- `Python_RL/models/quantitative_model.py`
  - TA-Lib-based indicators (RSI, MACD, Bollinger, ADX, etc.), statistical metrics (volatility, Sharpe, drawdown), macro and valuation metrics, momentum/volatility/support-resistance signals, confidence, and recommendation text.
- `Python_RL/models/mathematical_model.py`
  - Signals (mean reversion, momentum, volatility, correlation, regime), Kelly sizing, risk metrics, arbitrage opportunities, and valuation-aware recommendation.

## Utilities and services (`utils/`)
- **`supabase_service.py`**: CRUD for profiles, portfolios, positions, trades, goals, analytics, model performance, cache.
- **`api_key_validator.py`, `security.py`, `security_integration.py`, `security_monitor.py`**: Security helpers.
- **`logger.py`**: Structured logger factory.
- **`feature_engineer.py`, `data_standardizer.py`, `enhanced_data_standardizer.py`**: Feature and data normalization utilities.
- **`trading_calendar.py`, `state_manager.py`, `connection_pool.py`, `cache_manager.py`, `data_source_manager.py`**: Time-aware scheduling, state, caching, data access.

## Frontend (`trading-platform/frontend/`)
- **Framework**: Next.js + TypeScript, Tailwind UI.
- **Key pages**: Auth (login/signup), Dashboard (overview, algorithm insights, portfolio, setup).
- **Components**: `ModelStatusBanner`, `SupportedTickersAnalysis`, `IndividualTickerAnalysis`, `UserGoalForm`, plus reusable UI primitives under `components/ui/`.
- **Security UI**: Client-side input validation, XSS protection helpers, provider wrapper.

## Data and storage
- **Datasets**: Example CSVs under `Datasets/` (e.g., AAPL, NVDA) for local experiments.
- **SQLite**: Local DBs used by backend/AI modules for recommendations and metrics.
- **Supabase (optional)**: Cloud persistence for users, portfolios, trades, analytics, and caching.

## Deployment/ops
- **Docker/Kubernetes**: `Dockerfile.trading-api`, `docker-compose.yml`, and `kubernetes/deployment.yaml`.
- **Vercel/Next.js**: `vercel.json`, `prepare_vercel_deployment.sh`, and related guides (`VERCEL_*.md`).
- **CI-friendly scripts**: `start_*` scripts, `deploy_*` scripts, and infra configs in `terraform/`.

## Supported tickers
- API commonly lists: `AAPL, MSFT, TSLA, GOOGL, AMZN, META, NVDA, VOO`.
- Project’s primary evaluation focus is the five: **NVDA, AAPL, MSFT, GOOGL, AMZN**.

## Notes and limitations
- Accuracy depends on data freshness, feature windows, and model weights. Live results may differ from offline validation.
- Some providers are mocked in dev mode; configure keys for live data (Alpha Vantage, FactSet, news APIs, etc.).
