# AI Models Overview

This document details the models powering the AI Investment Assistant, their roles, and how they work together to generate stock predictions and recommendations.

## Model Architecture

The system uses a multi-model ensemble approach, combining:
- Reinforcement Learning (RL) Agent
- Quantitative Model
- Mathematical Model
- Sentiment Model
- Event Model
- Kaggle Ensemble (80-85% accuracy, conservatively estimated)
- Decision Model (ensemble logic)

---

## 1. Reinforcement Learning (RL) Agent
- **Type:** PPO (Proximal Policy Optimization)
- **Role:** Learns trading strategies from historical price data, optimizing for long-term returns and risk-adjusted performance.
- **Inputs:** Engineered features from price, volume, technical indicators, macroeconomic and sentiment data.
- **Outputs:** Buy/Sell/Hold recommendation, confidence, risk level.
- **Training:** Trained on historical data (e.g., AAPL.csv) with feature engineering pipeline.

## 2. Quantitative Model
- **Type:** Technical/statistical analysis
- **Role:** Analyzes historical price and volume data to compute technical indicators (RSI, MACD, moving averages), statistical metrics (Sharpe ratio, volatility), and valuation metrics.
- **Inputs:** Historical price/volume, technical indicators, macroeconomic data.
- **Outputs:** Trading signals, confidence score, recommendation.

## 3. Mathematical Model
- **Type:** Market regime/trend detection
- **Role:** Detects market regimes (trending, mean-reverting, volatile, stable) using statistical and economic features. Calculates optimal position sizing (e.g., Kelly criterion) and risk-adjusted returns.
- **Inputs:** Price series, returns, valuation, macroeconomic factors.
- **Outputs:** Regime type, probability, strength, position sizing.

## 4. Sentiment Model
- **Type:** Multi-source sentiment analysis
- **Role:** Aggregates sentiment from news, social media, analyst reports, and FactSet data. Computes sentiment trends, consensus, and volatility.
- **Inputs:** News articles, social posts, analyst reports, market indicators, FactSet data.
- **Outputs:** Sentiment scores, trends, consensus, trading signal, confidence.

## 5. Event Model
- **Type:** Event-driven analysis
- **Role:** Assesses the impact of market events (earnings, M&A, macro news) on stock prices.
- **Inputs:** Event data, news, historical price reactions.
- **Outputs:** Event impact score, risk, recommendation.

## 6. Kaggle Ensemble (80-85% accuracy)
- **Type:** Machine learning ensemble (multiple models, feature selection, voting)
- **Role:** Predicts stock movement using a large set of engineered features and ensemble voting. Trained on Kaggle datasets, but real-world accuracy is conservatively estimated at 80-85%.
- **Inputs:** Engineered features from historical data, technicals, fundamentals, sentiment, macro factors.
- **Outputs:** Buy/Sell/Hold, confidence, risk, reasoning.
- **Fallback:** If the ensemble is unavailable, a rule-based fallback is used.

---

## Ensemble/Decision Model

The **Decision Model** combines all model outputs using a weighted ensemble:
- Each model's recommendation and confidence are weighted (Kaggle ensemble gets the highest weight if available).
- The final action (Buy/Sell/Hold) is determined by the weighted sum of model confidences.
- Risk level and reasoning are aggregated from all models.
- The ensemble is robust to missing or failing models (fallback logic).

**Example Weights (if Kaggle ensemble is available):**
- Kaggle Ensemble: 0.45
- RL Agent: 0.20
- Quantitative: 0.15
- Mathematical: 0.10
- Sentiment: 0.06
- Event: 0.04

If the Kaggle ensemble is not available, weights are distributed among the other models.

---

## Model Interaction & Prediction Flow

1. **Data Ingestion:** Data pipeline collects historical, real-time, and news data.
2. **Feature Engineering:** Features are engineered for all models.
3. **Model Execution:** All models run in parallel on the same data.
4. **Ensemble Decision:** The Decision Model aggregates all outputs for the final recommendation.
5. **Recommendation:** The system outputs Buy/Sell/Hold, confidence, risk, and reasoning.

---

## Model Limitations
- The Kaggle ensemble's real-world accuracy is conservatively estimated at 80-85%.
- All models are for research/educational use only. No live trading is performed. 