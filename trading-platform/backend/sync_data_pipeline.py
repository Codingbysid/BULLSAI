import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import time
import logging
import socket
from requests.exceptions import ConnectionError, Timeout, RequestException

class SyncDataPipeline:
    """Synchronous data pipeline for web backend"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # API Keys from environment
        self.alpha_vantage_key = "demo"  # Will be overridden
        self.news_api_key = "demo"       # Will be overridden
        self.alpaca_api_key = "demo"     # Will be overridden
        self.alpaca_secret_key = "demo"  # Will be overridden
        self.alpaca_base_url = "https://paper-api.alpaca.markets/v2"
        
        # Network connectivity flag
        self.network_available = self._check_network_connectivity()
        
        # Session for requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AI-Trading-Assistant/1.0'
        })
        
        # Cache
        self.cache = {}
        self.cache_duration = timedelta(minutes=5)
        
        self.logger.info(f"Sync Data Pipeline initialized. Network available: {self.network_available}")
    
    def _check_network_connectivity(self) -> bool:
        """Check if network connectivity is available"""
        try:
            # Try to resolve a known hostname
            socket.gethostbyname("www.google.com")
            return True
        except socket.gaierror:
            self.logger.warning("Network connectivity check failed - DNS resolution not working")
            return False
        except Exception as e:
            self.logger.warning(f"Network connectivity check failed: {str(e)}")
            return False
    
    def set_api_keys(self, alpha_vantage_key: str, news_api_key: str, 
                    alpaca_api_key: str, alpaca_secret_key: str):
        """Set API keys for data fetching"""
        self.alpha_vantage_key = alpha_vantage_key
        self.news_api_key = news_api_key
        self.alpaca_api_key = alpaca_api_key
        self.alpaca_secret_key = alpaca_secret_key
        self.logger.info("API keys configured")
    
    def get_comprehensive_analysis(self, ticker: str, lookback_days: int = 30) -> Dict[str, Any]:
        """Get comprehensive analysis for a ticker"""
        self.logger.info(f"Getting comprehensive analysis for {ticker}")
        
        # Check if we have network connectivity
        if not self.network_available:
            self.logger.info(f"Network unavailable, using demo data for {ticker}")
            return self._get_demo_analysis(ticker)
        
        try:
            # Fetch historical data
            historical_data = self._fetch_alpha_vantage_data(ticker, lookback_days)
            
            # Fetch current market data
            market_data = self._fetch_market_data(ticker)
            
            # Fetch news data
            news_data = self._fetch_news_data(ticker, lookback_days)
            
            # Calculate technical indicators
            technical_analysis = self._calculate_technical_indicators(historical_data)
            
            # Analyze sentiment
            sentiment_analysis = self._analyze_sentiment(news_data)
            
            return {
                'ticker': ticker,
                'historical_data': historical_data,
                'market_data': market_data,
                'news_data': news_data,
                'technical_analysis': technical_analysis,
                'sentiment_analysis': sentiment_analysis,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive analysis for {ticker}: {str(e)}")
            return self._get_fallback_analysis(ticker)
    
    def _fetch_alpha_vantage_data(self, ticker: str, lookback_days: int) -> Optional[pd.DataFrame]:
        """Fetch historical data from Alpha Vantage"""
        if not self.network_available or self.alpha_vantage_key == "demo":
            self.logger.info(f"Using demo data for {ticker} (network unavailable or demo mode)")
            return self._get_demo_historical_data(ticker)
        
        try:
            url = "https://www.alphavantage.co/query"
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': ticker,
                'apikey': self.alpha_vantage_key,
                'outputsize': 'full' if lookback_days > 100 else 'compact'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'Time Series (Daily)' not in data:
                # Don't log as warning for demo mode or rate-limited requests
                if self.alpha_vantage_key != "demo":
                    self.logger.info(f"No time series data for {ticker} - may be rate limited or invalid ticker")
                return self._get_demo_historical_data(ticker)
            
            # Convert to DataFrame
            df = pd.DataFrame.from_dict(data['Time Series (Daily)'], orient='index')
            df.index = pd.to_datetime(df.index)
            df = df.astype(float)
            df.columns = ['open', 'high', 'low', 'close', 'volume']
            
            # Sort by date and get recent data
            df = df.sort_index()
            df = df.tail(lookback_days)
            
            self.logger.info(f"Fetched {len(df)} days of Alpha Vantage data for {ticker}")
            return df
            
        except (ConnectionError, Timeout, RequestException) as e:
            self.logger.warning(f"Network error fetching Alpha Vantage data for {ticker}: {str(e)}")
            return self._get_demo_historical_data(ticker)
        except Exception as e:
            self.logger.error(f"Error fetching Alpha Vantage data for {ticker}: {str(e)}")
            return self._get_demo_historical_data(ticker)
    
    def _fetch_market_data(self, ticker: str) -> Dict[str, Any]:
        """Fetch current market data"""
        if not self.network_available or self.alpha_vantage_key == "demo":
            self.logger.info(f"Using demo market data for {ticker}")
            return self._get_demo_market_data(ticker)
        
        try:
            url = "https://www.alphavantage.co/query"
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': ticker,
                'apikey': self.alpha_vantage_key
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'Global Quote' not in data:
                return self._get_demo_market_data(ticker)
            
            quote = data['Global Quote']
            
            return {
                'current_price': float(quote.get('05. price', 100.0)),
                'price_change': float(quote.get('09. change', 0.0)),
                'price_change_percent': quote.get('10. change percent', '0%'),
                'volume': int(quote.get('06. volume', 1000000)),
                'day_range': f"{quote.get('07. previous close', 99.0)} - {quote.get('03. high', 101.0)}",
                'market_status': 'open' if float(quote.get('05. price', 100.0)) > 0 else 'closed'
            }
            
        except (ConnectionError, Timeout, RequestException) as e:
            self.logger.warning(f"Network error fetching market data for {ticker}: {str(e)}")
            return self._get_demo_market_data(ticker)
        except Exception as e:
            self.logger.error(f"Error fetching market data for {ticker}: {str(e)}")
            return self._get_demo_market_data(ticker)
    
    def _fetch_news_data(self, ticker: str, lookback_days: int) -> List[Dict]:
        """Fetch news data"""
        if not self.network_available or self.news_api_key == "demo":
            self.logger.info(f"Using demo news data for {ticker}")
            return self._get_demo_news_data(ticker)
        
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': f'"{ticker}" OR "{ticker} stock" OR "{ticker} shares"',
                'from': start_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 50,
                'apiKey': self.news_api_key
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            articles = data.get('articles', [])
            self.logger.info(f"Fetched {len(articles)} news articles for {ticker}")
            
            return articles[:20]  # Limit to 20 articles
            
        except (ConnectionError, Timeout, RequestException) as e:
            self.logger.warning(f"Network error fetching news data for {ticker}: {str(e)}")
            return self._get_demo_news_data(ticker)
        except Exception as e:
            self.logger.error(f"Error fetching news data for {ticker}: {str(e)}")
            return self._get_demo_news_data(ticker)
    
    def _calculate_technical_indicators(self, df: Optional[pd.DataFrame]) -> Dict[str, Any]:
        """Calculate technical indicators"""
        if df is None or len(df) < 20:
            return self._get_placeholder_technical_analysis()
        
        try:
            close_prices = df['close']
            
            # RSI
            delta = close_prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            # MACD
            ema12 = close_prices.ewm(span=12).mean()
            ema26 = close_prices.ewm(span=26).mean()
            macd = ema12 - ema26
            signal = macd.ewm(span=9).mean()
            
            # Moving averages
            sma20 = close_prices.rolling(window=20).mean()
            sma50 = close_prices.rolling(window=50).mean()
            
            # Bollinger Bands
            bb_middle = close_prices.rolling(window=20).mean()
            bb_std = close_prices.rolling(window=20).std()
            bb_upper = bb_middle + (bb_std * 2)
            bb_lower = bb_middle - (bb_std * 2)
            
            # Get current values safely
            current_rsi = float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50.0
            current_macd = float(macd.iloc[-1]) if not pd.isna(macd.iloc[-1]) else 0.0
            current_signal = float(signal.iloc[-1]) if not pd.isna(signal.iloc[-1]) else 0.0
            current_close = float(close_prices.iloc[-1])
            
            # Get moving average values safely
            current_sma20 = float(sma20.iloc[-1]) if not pd.isna(sma20.iloc[-1]) else current_close
            current_sma50 = float(sma50.iloc[-1]) if not pd.isna(sma50.iloc[-1]) else current_close
            
            # Get Bollinger Band values safely
            current_bb_upper = float(bb_upper.iloc[-1]) if not pd.isna(bb_upper.iloc[-1]) else current_close * 1.05
            current_bb_middle = float(bb_middle.iloc[-1]) if not pd.isna(bb_middle.iloc[-1]) else current_close
            current_bb_lower = float(bb_lower.iloc[-1]) if not pd.isna(bb_lower.iloc[-1]) else current_close * 0.95
            
            # Calculate trends safely
            short_term_trend = 'up' if len(sma20) >= 5 and current_sma20 > float(sma20.iloc[-5]) else 'down'
            medium_term_trend = 'up' if len(sma50) >= 10 and current_sma50 > float(sma50.iloc[-10]) else 'down'
            
            return {
                'rsi': {
                    'value': round(current_rsi, 2),
                    'signal': 'oversold' if current_rsi < 30 else 'overbought' if current_rsi > 70 else 'neutral'
                },
                'macd': {
                    'value': round(current_macd, 4),
                    'signal': 'bullish' if current_macd > current_signal else 'bearish',
                    'signal_line': round(current_signal, 4)
                },
                'moving_averages': {
                    'sma20': round(current_sma20, 2),
                    'sma50': round(current_sma50, 2)
                },
                'bollinger_bands': {
                    'upper': round(current_bb_upper, 2),
                    'middle': round(current_bb_middle, 2),
                    'lower': round(current_bb_lower, 2)
                },
                'trend': {
                    'short_term': short_term_trend,
                    'medium_term': medium_term_trend
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating technical indicators: {str(e)}")
            return self._get_placeholder_technical_analysis()
    
    def _analyze_sentiment(self, news_data: List[Dict]) -> Dict[str, Any]:
        """Analyze sentiment from news data"""
        if not news_data:
            return {
                'score': 0,
                'sentiment': 'neutral',
                'article_count': 0,
                'positive_articles': 0,
                'negative_articles': 0,
                'neutral_articles': 0
            }
        
        try:
            # Simple keyword-based sentiment analysis
            positive_keywords = ['up', 'rise', 'gain', 'positive', 'bullish', 'growth', 'profit']
            negative_keywords = ['down', 'fall', 'loss', 'negative', 'bearish', 'decline', 'risk']
            
            positive_count = 0
            negative_count = 0
            neutral_count = 0
            
            for article in news_data:
                title = article.get('title', '') or ''
                description = article.get('description', '') or ''
                content = f"{title} {description}".lower()
                
                pos_score = sum(1 for word in positive_keywords if word in content)
                neg_score = sum(1 for word in negative_keywords if word in content)
                
                if pos_score > neg_score:
                    positive_count += 1
                elif neg_score > pos_score:
                    negative_count += 1
                else:
                    neutral_count += 1
            
            total_articles = len(news_data)
            sentiment_score = (positive_count - negative_count) / total_articles if total_articles > 0 else 0
            
            return {
                'score': round(sentiment_score, 3),
                'sentiment': 'positive' if sentiment_score > 0.1 else 'negative' if sentiment_score < -0.1 else 'neutral',
                'article_count': total_articles,
                'positive_articles': positive_count,
                'negative_articles': negative_count,
                'neutral_articles': neutral_count
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing sentiment: {str(e)}")
            return {
                'score': 0,
                'sentiment': 'neutral',
                'article_count': 0,
                'positive_articles': 0,
                'negative_articles': 0,
                'neutral_articles': 0
            }
    
    def _get_placeholder_market_data(self) -> Dict[str, Any]:
        """Get placeholder market data when API fails"""
        return {
            'current_price': 100.0,
            'price_change': 0.0,
            'price_change_percent': '0%',
            'volume': 1000000,
            'day_range': '99.0 - 101.0',
            'market_status': 'open'
        }
    
    def _get_placeholder_technical_analysis(self) -> Dict[str, Any]:
        """Get placeholder technical analysis when calculation fails"""
        return {
            'rsi': {'value': 50.0, 'signal': 'neutral'},
            'macd': {'value': 0.0, 'signal': 'neutral', 'signal_line': 0.0},
            'moving_averages': {'sma20': 100.0, 'sma50': 100.0},
            'bollinger_bands': {'upper': 105.0, 'middle': 100.0, 'lower': 95.0},
            'trend': {'short_term': 'neutral', 'medium_term': 'neutral'}
        }
    
    def _get_demo_analysis(self, ticker: str) -> Dict[str, Any]:
        """Get demo analysis with realistic data"""
        return {
            'ticker': ticker,
            'historical_data': self._get_demo_historical_data(ticker),
            'market_data': self._get_demo_market_data(ticker),
            'news_data': self._get_demo_news_data(ticker),
            'technical_analysis': self._calculate_technical_indicators(self._get_demo_historical_data(ticker)),
            'sentiment_analysis': self._analyze_sentiment(self._get_demo_news_data(ticker)),
            'timestamp': datetime.now().isoformat(),
            'demo_mode': True
        }
    
    def _get_demo_historical_data(self, ticker: str) -> pd.DataFrame:
        """Generate demo historical data"""
        # Generate realistic demo data based on ticker
        base_prices = {
            'AAPL': 150.0,
            'MSFT': 300.0,
            'TSLA': 200.0,
            'VOO': 400.0,
            'GOOGL': 2500.0,
            'AMZN': 3000.0
        }
        
        base_price = base_prices.get(ticker, 100.0)
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        
        # Generate realistic price movements with ticker-specific seed
        ticker_seed = hash(ticker) % 10000  # Use ticker-specific seed for consistent but different data
        np.random.seed(ticker_seed)
        
        # Different volatility for different stock types
        volatility_map = {
            'AAPL': 0.025,   # Moderate volatility
            'MSFT': 0.020,   # Lower volatility
            'TSLA': 0.045,   # High volatility
            'VOO': 0.015,    # Low volatility (ETF)
            'GOOGL': 0.030,  # Moderate-high volatility
            'AMZN': 0.035    # High volatility
        }
        volatility = volatility_map.get(ticker, 0.025)
        
        # Generate returns with trend bias for different stocks
        trend_bias = {
            'AAPL': 0.0008,   # Slight upward bias
            'MSFT': 0.0010,   # Slight upward bias
            'TSLA': 0.0005,   # Neutral with high volatility
            'VOO': 0.0006,    # Steady upward bias
            'GOOGL': 0.0007,  # Slight upward bias
            'AMZN': 0.0004    # Slight upward bias
        }
        bias = trend_bias.get(ticker, 0.0005)
        
        returns = np.random.normal(bias, volatility, len(dates))
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(max(prices[-1] * (1 + ret), base_price * 0.5))  # Prevent prices going too low
        
        # Generate OHLC data with realistic relationships
        df_data = []
        for i, price in enumerate(prices):
            daily_volatility = volatility * 0.5  # Intraday volatility
            
            # Open price (with some gap from previous close)
            if i == 0:
                open_price = price
            else:
                gap = np.random.normal(0, daily_volatility * 0.3)
                open_price = max(prices[i-1] * (1 + gap), price * 0.8)
            
            # High and low based on close price and daily volatility
            high_multiplier = 1 + abs(np.random.normal(0, daily_volatility))
            low_multiplier = 1 - abs(np.random.normal(0, daily_volatility))
            
            high_price = max(open_price, price) * high_multiplier
            low_price = min(open_price, price) * low_multiplier
            
            # Volume varies by ticker
            base_volume = {
                'AAPL': 80000000,
                'MSFT': 40000000,
                'TSLA': 120000000,
                'VOO': 5000000,
                'GOOGL': 25000000,
                'AMZN': 35000000
            }.get(ticker, 10000000)
            
            volume = int(max(base_volume * (0.5 + np.random.exponential(0.5)), base_volume * 0.1))
            
            df_data.append({
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(price, 2),
                'volume': volume
            })
        
        df = pd.DataFrame(df_data, index=dates)
        return df
    
    def _get_demo_market_data(self, ticker: str) -> Dict[str, Any]:
        """Get demo market data"""
        # Use ticker-specific seed for consistent results
        ticker_seed = hash(ticker) % 10000
        np.random.seed(ticker_seed)
        
        base_prices = {
            'AAPL': 150.0,
            'MSFT': 300.0,
            'TSLA': 200.0,
            'VOO': 400.0,
            'GOOGL': 2500.0,
            'AMZN': 3000.0
        }
        
        base_price = base_prices.get(ticker, 100.0)
        
        # Different volatility for current price movement
        volatility_map = {
            'AAPL': 0.02,
            'MSFT': 0.015,
            'TSLA': 0.04,
            'VOO': 0.01,
            'GOOGL': 0.025,
            'AMZN': 0.03
        }
        volatility = volatility_map.get(ticker, 0.02)
        
        # Generate current price with some realistic variation
        price_variation = np.random.normal(0, volatility)
        current_price = base_price * (1 + price_variation)
        price_change = current_price - base_price
        price_change_percent = (price_change / base_price) * 100
        
        # Volume varies by ticker
        base_volume = {
            'AAPL': 80000000,
            'MSFT': 40000000,
            'TSLA': 120000000,
            'VOO': 5000000,
            'GOOGL': 25000000,
            'AMZN': 35000000
        }.get(ticker, 10000000)
        
        current_volume = int(base_volume * (0.8 + np.random.exponential(0.4)))
        
        return {
            'current_price': round(current_price, 2),
            'price_change': round(price_change, 2),
            'price_change_percent': f"{price_change_percent:+.2f}%",
            'volume': current_volume,
            'day_range': f"{current_price * 0.985:.2f} - {current_price * 1.015:.2f}",
            'market_status': 'open'
        }
    
    def _get_demo_news_data(self, ticker: str) -> List[Dict]:
        """Get demo news data"""
        demo_articles = [
            {
                'title': f'{ticker} Stock Shows Strong Performance in Q2',
                'description': f'Analysts are bullish on {ticker} as the company reports strong quarterly results.',
                'publishedAt': (datetime.now() - timedelta(days=1)).isoformat(),
                'url': f'https://demo-news.com/{ticker.lower()}-q2-results',
                'source': {'name': 'Demo Financial News'}
            },
            {
                'title': f'{ticker} Announces New Product Launch',
                'description': f'{ticker} is set to launch innovative new products that could drive growth.',
                'publishedAt': (datetime.now() - timedelta(days=2)).isoformat(),
                'url': f'https://demo-news.com/{ticker.lower()}-product-launch',
                'source': {'name': 'Demo Business Daily'}
            },
            {
                'title': f'Market Analysts Rate {ticker} as Buy',
                'description': f'Leading analysts have upgraded {ticker} stock rating to buy with strong growth potential.',
                'publishedAt': (datetime.now() - timedelta(days=3)).isoformat(),
                'url': f'https://demo-news.com/{ticker.lower()}-analyst-rating',
                'source': {'name': 'Demo Investment Weekly'}
            }
        ]
        
        return demo_articles
    
    def _get_fallback_analysis(self, ticker: str) -> Dict[str, Any]:
        """Get fallback analysis when everything fails"""
        return {
            'ticker': ticker,
            'historical_data': None,
            'market_data': self._get_placeholder_market_data(),
            'news_data': [],
            'technical_analysis': self._get_placeholder_technical_analysis(),
            'sentiment_analysis': {
                'score': 0,
                'sentiment': 'neutral',
                'article_count': 0,
                'positive_articles': 0,
                'negative_articles': 0,
                'neutral_articles': 0
            },
            'timestamp': datetime.now().isoformat(),
            'error': 'Data fetching failed, using fallback data'
        } 