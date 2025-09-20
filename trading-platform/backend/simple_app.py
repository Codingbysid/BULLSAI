from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
import os
import sys
import json
import pandas as pd
from datetime import datetime
import asyncio
import threading
import numpy as np

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Try to import Supabase
try:
    from supabase import create_client, Client
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_ANON_KEY')
    if supabase_url and supabase_key:
        supabase: Client = create_client(supabase_url, supabase_key)
        SUPABASE_AVAILABLE = True
        print("✅ Supabase client initialized")
    else:
        SUPABASE_AVAILABLE = False
        print("⚠️ Supabase credentials not found")
except ImportError:
    SUPABASE_AVAILABLE = False
    print("⚠️ Supabase not available")

# Global variables for trading system components
portfolio_manager = None
decision_model = None
profile_manager = None
data_manager = None

# Mock data for testing
MOCK_PORTFOLIO = {
    "total_value": 10000.00,
    "cash": 5000.00,
    "invested": 5000.00,
    "profit_loss": 250.00,
    "positions": [
        {
            "ticker": "AAPL",
            "shares": 10,
            "avg_price": 150.00,
            "current_price": 155.00,
            "value": 1550.00,
            "profit_loss": 50.00
        },
        {
            "ticker": "TSLA",
            "shares": 5,
            "avg_price": 180.00,
            "current_price": 175.00,
            "value": 875.00,
            "profit_loss": -25.00
        }
    ],
    "position_count": 2
}

MOCK_RECOMMENDATIONS = {
    "AAPL": {
        "recommendation": "BUY",
        "confidence": 0.75,
        "reasoning": "Strong fundamentals and positive technical indicators",
        "target_price": 165.00,
        "stop_loss": 145.00,
        "risk_reward_ratio": 2.5,
        "timestamp": datetime.now().isoformat()
    },
    "TSLA": {
        "recommendation": "HOLD",
        "confidence": 0.60,
        "reasoning": "Mixed signals with some volatility concerns",
        "target_price": 180.00,
        "stop_loss": 170.00,
        "risk_reward_ratio": 1.5,
        "timestamp": datetime.now().isoformat()
    }
}

# Available stocks list
AVAILABLE_STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX", 
    "AMD", "INTC", "CRM", "ORCL", "ADBE", "PYPL", "UBER", "LYFT",
    "SPOT", "SNAP", "TWTR", "SQ", "ROKU", "ZM", "SHOP", "OKTA"
]

def load_stock_data():
    """Load historical stock data from CSV files"""
    try:
        datasets_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Datasets')
        data_sources = {}
        
        # Load AAPL data
        aapl_path = os.path.join(datasets_path, 'AAPL.csv')
        if os.path.exists(aapl_path):
            aapl_data = pd.read_csv(aapl_path)
            data_sources['AAPL'] = aapl_data
            print(f"Loaded AAPL data: {len(aapl_data)} records")
        
        # Load stocks list
        stocks_path = os.path.join(datasets_path, 'stocks.csv')
        if os.path.exists(stocks_path):
            stocks_data = pd.read_csv(stocks_path)
            data_sources['stocks'] = stocks_data
            print(f"Loaded stocks data: {len(stocks_data)} records")
        
        return data_sources
    except Exception as e:
        print(f"Error loading stock data: {e}")
        return {}

def calculate_technical_indicators(df):
    """Calculate technical indicators for a stock"""
    if df.empty:
        return {}
    
    try:
        # Ensure we have the required columns
        if 'Close' not in df.columns:
            return {}
        
        close_prices = df['Close'].values
        
        # Calculate SMA
        sma_20 = df['Close'].rolling(window=20).mean().iloc[-1] if len(df) >= 20 else close_prices[-1]
        sma_50 = df['Close'].rolling(window=50).mean().iloc[-1] if len(df) >= 50 else close_prices[-1]
        
        # Calculate EMA
        ema_12 = df['Close'].ewm(span=12).mean().iloc[-1]
        ema_26 = df['Close'].ewm(span=26).mean().iloc[-1]
        
        # Calculate RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean().iloc[-1]
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean().iloc[-1]
        rs = gain / loss if loss != 0 else 0
        rsi = 100 - (100 / (1 + rs))
        
        # Calculate MACD
        macd = ema_12 - ema_26
        macd_signal = df['Close'].ewm(span=9).mean().iloc[-1]
        macd_histogram = macd - macd_signal
        
        # Calculate Bollinger Bands
        bb_middle = df['Close'].rolling(window=20).mean().iloc[-1]
        bb_std = df['Close'].rolling(window=20).std().iloc[-1]
        bb_upper = bb_middle + (bb_std * 2)
        bb_lower = bb_middle - (bb_std * 2)
        
        return {
            "sma_20": float(sma_20),
            "sma_50": float(sma_50),
            "ema_12": float(ema_12),
            "ema_26": float(ema_26),
            "rsi": float(rsi),
            "macd": float(macd),
            "macd_signal": float(macd_signal),
            "macd_histogram": float(macd_histogram),
            "bollinger_upper": float(bb_upper),
            "bollinger_middle": float(bb_middle),
            "bollinger_lower": float(bb_lower)
        }
    except Exception as e:
        print(f"Error calculating technical indicators: {e}")
        return {}

# Load data on startup
stock_data = load_stock_data()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Trading API is running',
        'timestamp': datetime.now().isoformat(),
        'data_sources': list(stock_data.keys()),
        'models_loaded': 'mock_mode'
    })

@app.route('/api/stocks/available', methods=['GET'])
def get_available_stocks():
    """Get list of available stocks"""
    return jsonify({
        'status': 'success',
        'data': AVAILABLE_STOCKS,
        'count': len(AVAILABLE_STOCKS),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/stocks/<ticker>/data', methods=['GET'])
def get_stock_data(ticker):
    """Get historical stock data"""
    try:
        ticker = ticker.upper()
        
        if ticker in stock_data:
            df = stock_data[ticker]
            # Convert to JSON-serializable format
            data = df.tail(100).to_dict('records')  # Last 100 records
            return jsonify({
                'status': 'success',
                'data': data,
                'ticker': ticker,
                'records': len(data),
                'timestamp': datetime.now().isoformat()
            })
        else:
            # Return mock data for other tickers
            mock_data = []
            base_price = 100 + np.random.randint(0, 200)
            for i in range(100):
                date = datetime.now() - pd.Timedelta(days=100-i)
                price = base_price + np.random.normal(0, 5)
                mock_data.append({
                    'Date': date.strftime('%Y-%m-%d'),
                    'Open': price + np.random.normal(0, 2),
                    'High': price + abs(np.random.normal(0, 3)),
                    'Low': price - abs(np.random.normal(0, 3)),
                    'Close': price,
                    'Volume': np.random.randint(1000000, 10000000)
                })
            
            return jsonify({
                'status': 'success',
                'data': mock_data,
                'ticker': ticker,
                'records': len(mock_data),
                'timestamp': datetime.now().isoformat()
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/stocks/<ticker>/indicators', methods=['GET'])
def get_stock_indicators(ticker):
    """Get technical indicators for a stock"""
    try:
        ticker = ticker.upper()
        
        if ticker in stock_data:
            df = stock_data[ticker]
            indicators = calculate_technical_indicators(df)
        else:
            # Mock indicators for other tickers
            indicators = {
                "sma_20": 150.0 + np.random.normal(0, 10),
                "sma_50": 145.0 + np.random.normal(0, 10),
                "ema_12": 152.0 + np.random.normal(0, 10),
                "ema_26": 148.0 + np.random.normal(0, 10),
                "rsi": 60.0 + np.random.normal(0, 10),
                "macd": 2.0 + np.random.normal(0, 1),
                "macd_signal": 1.5 + np.random.normal(0, 1),
                "macd_histogram": 0.5 + np.random.normal(0, 0.5),
                "bollinger_upper": 160.0 + np.random.normal(0, 5),
                "bollinger_middle": 150.0 + np.random.normal(0, 5),
                "bollinger_lower": 140.0 + np.random.normal(0, 5)
            }
        
        return jsonify({
            'status': 'success',
            'data': indicators,
            'ticker': ticker,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/portfolio/<user_id>', methods=['GET'])
def get_portfolio(user_id):
    """Get user portfolio"""
    try:
        # Return mock portfolio for now
        return jsonify({
            'status': 'success',
            'data': MOCK_PORTFOLIO,
            'user_id': user_id,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'data': MOCK_PORTFOLIO  # Fallback to mock data
        }), 200

@app.route('/api/portfolio/<user_id>/positions', methods=['GET'])
def get_portfolio_positions(user_id):
    """Get user portfolio positions"""
    try:
        return jsonify({
            'status': 'success',
            'data': MOCK_PORTFOLIO['positions'],
            'user_id': user_id,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/portfolio/<user_id>/performance', methods=['GET'])
def get_portfolio_performance(user_id):
    """Get user portfolio performance"""
    try:
        performance = {
            'total_return': 2.5,
            'daily_return': 0.5,
            'weekly_return': 1.2,
            'monthly_return': 3.8,
            'volatility': 0.15,
            'sharpe_ratio': 1.2,
            'max_drawdown': -0.08
        }
        
        return jsonify({
            'status': 'success',
            'data': performance,
            'user_id': user_id,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/recommendations/generate', methods=['POST'])
def generate_recommendations():
    """Generate trading recommendations"""
    try:
        data = request.get_json()
        ticker = data.get('ticker', 'AAPL').upper()
        
        # Return mock recommendation
        if ticker in MOCK_RECOMMENDATIONS:
            recommendation = MOCK_RECOMMENDATIONS[ticker]
        else:
            recommendation = {
                "recommendation": "HOLD",
                "confidence": 0.50,
                "reasoning": "Limited data available for analysis",
                "target_price": 0.00,
                "stop_loss": 0.00,
                "risk_reward_ratio": 1.0,
                "timestamp": datetime.now().isoformat()
            }
        
        return jsonify({
            'status': 'success',
            'data': {
                'ticker': ticker,
                'recommendation': recommendation,
                'timestamp': datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'data': {
                'ticker': 'AAPL',
                'recommendation': {
                    "recommendation": "HOLD",
                    "confidence": 0.50,
                    "reasoning": "Error in analysis",
                    "timestamp": datetime.now().isoformat()
                }
            }
        }), 200

@app.route('/api/stocks/<ticker>/quote', methods=['GET'])
def get_stock_quote(ticker):
    """Get real-time stock quote"""
    try:
        ticker = ticker.upper()
        
        # Mock real-time data
        mock_quotes = {
            'AAPL': {
                'price': 155.30,
                'change': 2.50,
                'change_percent': '+1.64%',
                'volume': 50000000,
                'market_cap': 2400000000000,
                'pe_ratio': 25.5
            },
            'TSLA': {
                'price': 175.20,
                'change': -2.80,
                'change_percent': '-1.57%',
                'volume': 35000000,
                'market_cap': 550000000000,
                'pe_ratio': 45.2
            },
            'GOOGL': {
                'price': 2850.00,
                'change': 15.00,
                'change_percent': '+0.53%',
                'volume': 15000000,
                'market_cap': 1800000000000,
                'pe_ratio': 28.1
            }
        }
        
        quote = mock_quotes.get(ticker, {
            'price': 100.00 + np.random.normal(0, 20),
            'change': np.random.normal(0, 5),
            'change_percent': f"{np.random.choice(['+', '-'])}{abs(np.random.normal(0, 2)):.2f}%",
            'volume': np.random.randint(1000000, 50000000),
            'market_cap': np.random.randint(1000000000, 5000000000000),
            'pe_ratio': np.random.normal(20, 10)
        })
        
        return jsonify({
            'status': 'success',
            'data': {
                'ticker': ticker,
                'quote': quote,
                'timestamp': datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/profile', methods=['GET'])
def get_user_profile():
    """Get user profile (for tests expecting /api/profile)"""
    try:
        # Get user_id from query params or headers
        user_id = request.args.get('user_id') or request.headers.get('X-User-ID', 'demo_user_123')
        
        # Mock user profile
        profile = {
            'user_id': user_id,
            'name': 'Demo User',
            'email': 'demo@example.com',
            'risk_tolerance': 'moderate',
            'investment_goals': ['growth', 'income'],
            'preferred_sectors': ['technology', 'healthcare'],
            'created_at': '2025-01-01T00:00:00Z',
            'updated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'data': profile
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/features/extract', methods=['POST'])
def extract_features():
    """Extract features for ML models"""
    try:
        data = request.get_json()
        ticker = data.get('ticker', 'AAPL')
        
        # Mock feature extraction
        features = {
            'technical_indicators': {
                'rsi': 65.5,
                'macd': 2.1,
                'sma_20': 150.0,
                'sma_50': 145.0
            },
            'price_features': {
                'price_change': 2.5,
                'volume_change': 0.1,
                'volatility': 0.15
            },
            'sentiment_features': {
                'news_sentiment': 0.6,
                'social_sentiment': 0.7
            }
        }
        
        return jsonify({
            'status': 'success',
            'data': features,
            'ticker': ticker
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/analysis/<ticker>', methods=['GET'])
def analyze_stock(ticker):
    """Analyze a specific stock"""
    try:
        ticker = ticker.upper()
        
        # Mock analysis
        analysis = {
            'ticker': ticker,
            'recommendation': 'BUY' if ticker == 'AAPL' else 'HOLD',
            'confidence': 0.75,
            'reasoning': f'Analysis based on technical indicators and market sentiment for {ticker}',
            'risk_level': 'medium',
            'current_price': 155.30 if ticker == 'AAPL' else 100.00 + np.random.normal(0, 20),
            'price_change': 2.50 if ticker == 'AAPL' else np.random.normal(0, 5),
            'price_change_percent': '+1.64%' if ticker == 'AAPL' else f"{np.random.choice(['+', '-'])}{abs(np.random.normal(0, 2)):.2f}%",
            'volume': 50000000 if ticker == 'AAPL' else np.random.randint(1000000, 50000000),
            'timestamp': datetime.now().isoformat(),
            'technical_indicators': {
                'rsi': 65.5 + np.random.normal(0, 10),
                'macd': 'bullish' if np.random.random() > 0.5 else 'bearish',
                'moving_averages': 'above_50_day' if np.random.random() > 0.5 else 'below_50_day'
            }
        }
        
        return jsonify({
            'status': 'success',
            'data': analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/trade/record', methods=['POST'])
def record_trade():
    """Record a trade"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['ticker', 'action', 'quantity', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'status': 'error',
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate data types
        try:
            quantity = int(data['quantity'])
            price = float(data['price'])
        except (ValueError, TypeError):
            return jsonify({
                'status': 'error',
                'error': 'Invalid quantity or price format'
            }), 400
        
        # Validate values
        if quantity <= 0 or price <= 0:
            return jsonify({
                'status': 'error',
                'error': 'Quantity and price must be positive'
            }), 400
        
        # Mock trade recording
        trade_record = {
            'id': f'trade_{datetime.now().timestamp()}',
            'ticker': data['ticker'].upper(),
            'action': data['action'],
            'quantity': quantity,
            'price': price,
            'timestamp': datetime.now().isoformat(),
            'user_notes': data.get('user_notes', ''),
            'total_value': quantity * price
        }
        
        return jsonify({
            'status': 'success',
            'data': trade_record,
            'message': 'Trade recorded successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/profile', methods=['POST'])
def create_user_profile():
    """Create user profile"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'name', 'email', 'risk_tolerance']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'status': 'error',
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create profile
        profile = {
            'user_id': data['user_id'],
            'name': data['name'],
            'email': data['email'],
            'risk_tolerance': data['risk_tolerance'],
            'investment_goals': data.get('investment_goals', ['growth']),
            'preferred_sectors': data.get('preferred_sectors', ['technology']),
            'initial_capital': data.get('initial_capital', 10000.0),
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'data': profile,
            'message': 'Profile created successfully'
        }), 201
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/profile', methods=['PUT'])
def update_user_profile():
    """Update user profile"""
    try:
        data = request.get_json()
        
        if 'user_id' not in data:
            return jsonify({
                'status': 'error',
                'error': 'Missing user_id'
            }), 400
        
        # Update profile
        profile = {
            'user_id': data['user_id'],
            'name': data.get('name', 'Updated User'),
            'email': data.get('email', 'updated@example.com'),
            'risk_tolerance': data.get('risk_tolerance', 'moderate'),
            'investment_goals': data.get('investment_goals', ['growth']),
            'preferred_sectors': data.get('preferred_sectors', ['technology']),
            'initial_capital': data.get('initial_capital', 10000.0),
            'updated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'data': profile,
            'message': 'Profile updated successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/profiles/<user_id>', methods=['GET'])
def get_simple_user_profile(user_id):
    """Get user profile (simple app version)"""
    try:
        # Mock user profile
        profile = {
            'user_id': user_id,
            'name': 'Demo User',
            'email': 'demo@example.com',
            'risk_tolerance': 'moderate',
            'investment_goals': ['growth', 'income'],
            'preferred_sectors': ['technology', 'healthcare'],
            'created_at': '2025-01-01T00:00:00Z',
            'updated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'data': profile
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/auth/login', methods=['POST'])
def login_user():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                'status': 'error',
                'error': 'Email and password required'
            }), 400
        
        # Mock authentication
        if data['email'] == 'demo@example.com' and data['password'] == 'password':
            return jsonify({
                'status': 'success',
                'data': {
                    'user_id': 'demo_user_123',
                    'email': data['email'],
                    'token': 'mock_jwt_token_' + str(int(datetime.now().timestamp())),
                    'expires_at': (datetime.now() + pd.Timedelta(hours=24)).isoformat()
                },
                'message': 'Login successful'
            })
        else:
            return jsonify({
                'status': 'error',
                'error': 'Invalid credentials'
            }), 401
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/auth/signup', methods=['POST'])
def signup_user():
    """User signup endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                'status': 'error',
                'error': 'Email and password required'
            }), 400
        
        # Mock signup
        user_id = f'user_{int(datetime.now().timestamp())}'
        
        return jsonify({
            'status': 'success',
            'data': {
                'user_id': user_id,
                'email': data['email'],
                'token': 'mock_jwt_token_' + str(int(datetime.now().timestamp())),
                'expires_at': (datetime.now() + pd.Timedelta(hours=24)).isoformat()
            },
            'message': 'Signup successful'
        }), 201
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/model/status', methods=['GET'])
def model_status():
    """Get model status"""
    try:
        status = {
            'models': {
                'kaggle_ensemble': 'mock_mode',
                'rl_agent': 'mock_mode',
                'sentiment_analysis': 'mock_mode',
                'quantitative_analysis': 'mock_mode',
                'mathematical_model': 'mock_mode',
                'data_pipeline': 'mock_mode'
            },
            'overall_status': 'mock_mode',
            'loaded_models': 0,
            'total_models': 6,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify({
            'status': 'success',
            'data': status
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/model/initialize', methods=['POST'])
def initialize_model():
    """Initialize AI model"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'model_type': data.get('model_type', 'ensemble'),
                'status': 'initialized',
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Model initialized successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/backtest/run', methods=['POST'])
def run_backtest():
    """Run backtesting"""
    try:
        data = request.get_json()
        
        # Mock backtest results
        results = {
            'total_return': 15.5,
            'sharpe_ratio': 1.2,
            'max_drawdown': -0.08,
            'win_rate': 0.65,
            'total_trades': 45,
            'profitable_trades': 29
        }
        
        return jsonify({
            'status': 'success',
            'data': results,
            'message': 'Backtest completed successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/model/metrics', methods=['POST'])
def get_model_metrics():
    """Get model performance metrics"""
    try:
        data = request.get_json()
        
        # Mock metrics
        metrics = {
            'accuracy': 0.85,
            'precision': 0.82,
            'recall': 0.78,
            'f1_score': 0.80,
            'confusion_matrix': [[45, 5], [8, 42]]
        }
        
        return jsonify({
            'status': 'success',
            'data': metrics
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/model/optimize', methods=['POST'])
def optimize_model():
    """Optimize model hyperparameters"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'best_params': {
                    'learning_rate': 0.001,
                    'batch_size': 32,
                    'epochs': 100
                },
                'best_score': 0.87,
                'optimization_time': 120.5
            },
            'message': 'Model optimization completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/sync/status', methods=['GET'])
def get_data_sync_status():
    """Get data synchronization status"""
    try:
        status = {
            'last_sync': datetime.now().isoformat(),
            'sync_status': 'completed',
            'data_sources': ['AAPL', 'stocks'],
            'records_synced': 10157
        }
        
        return jsonify({
            'status': 'success',
            'data': status
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/refresh', methods=['POST'])
def refresh_data():
    """Refresh data sources"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'refresh_status': 'completed',
                'sources_updated': ['AAPL', 'stocks'],
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data refresh completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/update', methods=['POST'])
def update_data():
    """Update data sources"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'update_status': 'completed',
                'sources_updated': data.get('sources', ['AAPL']),
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data update completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/backup', methods=['POST'])
def backup_data():
    """Backup data"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'backup_status': 'completed',
                'backup_id': f'backup_{int(datetime.now().timestamp())}',
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data backup completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/recover', methods=['POST'])
def recover_data():
    """Recover data"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'recovery_status': 'completed',
                'recovery_id': data.get('backup_id', 'latest'),
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data recovery completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/process', methods=['POST'])
def process_data():
    """Process data"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'processing_status': 'completed',
                'records_processed': 1000,
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data processing completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/data/fetch', methods=['POST'])
def fetch_data():
    """Fetch data"""
    try:
        data = request.get_json()
        
        return jsonify({
            'status': 'success',
            'data': {
                'fetch_status': 'completed',
                'records_fetched': 500,
                'timestamp': datetime.now().isoformat()
            },
            'message': 'Data fetch completed'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/learning-progress', methods=['GET'])
def get_learning_progress():
    """Get learning progress"""
    try:
        progress = {
            'total_lessons': 20,
            'completed_lessons': 12,
            'current_lesson': 'Technical Analysis Basics',
            'progress_percentage': 60.0,
            'streak_days': 7,
            'points_earned': 850
        }
        
        return jsonify({
            'status': 'success',
            'data': progress
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

# Socket.IO events
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    socketio.emit('status', {'message': 'Connected to trading API'})

@socketio.on('request_portfolio_update')
def handle_portfolio_update():
    socketio.emit('portfolio_update', MOCK_PORTFOLIO)

@socketio.on('request_analysis_update')
def handle_analysis_update():
    socketio.emit('analysis_update', MOCK_RECOMMENDATIONS)

if __name__ == '__main__':
    print("Starting simplified trading API server...")
    print(f"Data sources loaded: {list(stock_data.keys())}")
    print("Server running in mock mode - using simulated data")
    print(f"Supabase available: {SUPABASE_AVAILABLE}")
    socketio.run(app, host='0.0.0.0', port=5001, debug=True, allow_unsafe_werkzeug=True)
