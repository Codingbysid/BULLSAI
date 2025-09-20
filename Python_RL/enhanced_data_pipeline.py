"""
Enhanced Data Pipeline with News API and Alpaca Integration
Comprehensive financial data collection for AI trading assistant
"""

import asyncio
import aiohttp
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import json
import time
from textblob import TextBlob
import warnings
warnings.filterwarnings('ignore')

from utils.logger import get_logger
from config import Config

class EnhancedDataPipeline:
    """Enhanced data pipeline with News API and Alpaca integration for trading assistant"""
    
    def __init__(self):
        self.config = Config()
        self.logger = get_logger(__name__)
        self.cache = {}
        self.cache_duration = timedelta(minutes=5)
        
        # Session management - initialize immediately for synchronous use
        self.session = None
        self._init_session()
        
        # Initialize API clients
        self._init_alpha_vantage()
        self._init_news_api()
        self._init_alpaca_api()
        
        # Data storage
        self.historical_data = {}
        self.news_data = {}
        self.sentiment_data = {}
        
        self.logger.info("Enhanced Data Pipeline initialized for trading assistant")

    def _init_session(self):
        """Initialize the aiohttp session for synchronous use"""
        try:
            import aiohttp
            # Create session lazily when first needed
            self.session = None
        except Exception as e:
            self.logger.error(f"Failed to initialize session: {str(e)}")
            self.session = None

    async def _ensure_session(self):
        """Ensure session is initialized"""
        if self.session is None:
            try:
                import aiohttp
                connector = aiohttp.TCPConnector(limit=20, limit_per_host=10)
                timeout = aiohttp.ClientTimeout(total=60)
                self.session = aiohttp.ClientSession(connector=connector, timeout=timeout)
            except Exception as e:
                self.logger.error(f"Failed to create session: {str(e)}")
                self.session = None

    async def __aenter__(self):
        """Async context manager entry"""
        if not self.session:
            connector = aiohttp.TCPConnector(limit=20, limit_per_host=10)
            timeout = aiohttp.ClientTimeout(total=60)
            self.session = aiohttp.ClientSession(connector=connector, timeout=timeout)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()

    async def close(self):
        """Close all resources properly"""
        try:
            if self.session and not self.session.closed:
                await self.session.close()
                self.session = None
                self.logger.info("Enhanced data pipeline session closed")
        except Exception as e:
            self.logger.error(f"Error closing session: {str(e)}")
        finally:
            self.cache.clear()

    def _init_alpha_vantage(self):
        """Initialize Alpha Vantage API client"""
        try:
            self.alpha_vantage_key = self.config.ALPHA_VANTAGE_API_KEY
            
            if self.alpha_vantage_key and self.alpha_vantage_key != 'your_alpha_vantage_api_key':
                self.logger.info("Alpha Vantage client initialized")
            else:
                self.logger.warning("Alpha Vantage API key not configured")
                self.alpha_vantage_key = None
        except Exception as e:
            self.logger.error(f"Failed to initialize Alpha Vantage: {str(e)}")
            self.alpha_vantage_key = None

    def _init_news_api(self):
        """Initialize News API client"""
        try:
            self.news_api_key = self.config.NEWS_API_KEY
            
            if self.news_api_key and self.news_api_key != 'your_news_api_key':
                self.logger.info("News API client initialized")
            else:
                self.logger.warning("News API key not configured")
                self.news_api_key = None
        except Exception as e:
            self.logger.error(f"Failed to initialize News API: {str(e)}")
            self.news_api_key = None

    def _init_alpaca_api(self):
        """Initialize Alpaca API client"""
        try:
            self.alpaca_api_key = self.config.ALPACA_API_KEY
            self.alpaca_secret_key = self.config.ALPACA_SECRET_KEY
            self.alpaca_base_url = self.config.ALPACA_BASE_URL
            
            if (self.alpaca_api_key and self.alpaca_api_key != 'your_alpaca_api_key' and 
                self.alpaca_secret_key and self.alpaca_secret_key != 'your_alpaca_secret_key'):
                self.logger.info("Alpaca API client initialized")
            else:
                self.logger.warning("Alpaca API credentials not configured")
                self.alpaca_api_key = None
                self.alpaca_secret_key = None
        except Exception as e:
            self.logger.error(f"Failed to initialize Alpaca API: {str(e)}")
            self.alpaca_api_key = None
            self.alpaca_secret_key = None

    async def get_comprehensive_analysis(self, ticker: str, lookback_days: int = 60) -> Dict:
        """Get comprehensive analysis for trading assistant suggestions"""
        
        try:
            self.logger.info(f"Getting comprehensive analysis for {ticker}")
            
            # Fetch all data sources
            historical_data = await self._fetch_historical_data(ticker, lookback_days)
            news_data = await self._fetch_news_data(ticker, lookback_days)
            market_data = await self._fetch_market_data(ticker)
            
            # Calculate technical indicators
            technical_indicators = self._calculate_technical_indicators(historical_data) if historical_data is not None else self._get_placeholder_technical_indicators()
            
            # Perform sentiment analysis
            sentiment_analysis = self._analyze_sentiment(news_data, historical_data) if historical_data is not None else self._get_placeholder_sentiment()
            
            # Generate trading insights
            trading_insights = self._generate_trading_insights(
                ticker, historical_data, technical_indicators, sentiment_analysis, market_data
            ) if historical_data is not None else {}
            
            return {
                'ticker': ticker,
                'timestamp': datetime.now().isoformat(),
                'market_data': market_data,
                'technical_indicators': technical_indicators,
                'sentiment_analysis': sentiment_analysis,
                'trading_insights': trading_insights,
                'data_sources': {
                    'alpaca_available': bool(self.alpaca_api_key),
                    'news_api_available': bool(self.news_api_key),
                    'alpha_vantage_available': bool(self.alpha_vantage_key)
                },
                'data_quality': self._assess_data_quality(historical_data, news_data) if historical_data is not None else {'quality': 'low', 'reason': 'No historical data available'}
            }
            
        except Exception as e:
            self.logger.error(f"Error getting analysis for {ticker}: {str(e)}")
            return self._get_placeholder_analysis(ticker)

    async def _fetch_historical_data(self, ticker: str, lookback_days: int) -> Optional[pd.DataFrame]:
        """Fetch historical data from Alpaca (primary) or Alpha Vantage (fallback)"""
        
        # Try Alpaca first
        if self.alpaca_api_key:
            data = await self._fetch_alpaca_data(ticker, lookback_days)
            if data is not None:
                return data
        
        # Fallback to Alpha Vantage
        if self.alpha_vantage_key:
            data = await self._fetch_alpha_vantage_data(ticker, lookback_days)
            if data is not None:
                return data
        
        return None

    async def _fetch_alpaca_data(self, ticker: str, lookback_days: int) -> Optional[pd.DataFrame]:
        """Fetch historical data from Alpaca API"""
        
        try:
            await self._ensure_session()
            if self.session is None:
                return None
                
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            url = f"{self.alpaca_base_url}/stocks/{ticker}/bars"
            params = {
                'start': start_date.strftime('%Y-%m-%d'),
                'end': end_date.strftime('%Y-%m-%d'),
                'timeframe': '1Day',
                'adjustment': 'all'
            }
            
            headers = {
                'APCA-API-KEY-ID': self.alpaca_api_key,
                'APCA-API-SECRET-KEY': self.alpaca_secret_key
            }
            
            async with self.session.get(url, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if 'bars' in data and data['bars']:
                        bars = data['bars']
                        df_data = []
                        
                        for bar in bars:
                            df_data.append({
                                'Date': pd.to_datetime(bar['t']),
                                'Open': float(bar['o']),
                                'High': float(bar['h']),
                                'Low': float(bar['l']),
                                'Close': float(bar['c']),
                                'Volume': int(bar['v'])
                            })
                        
                        df = pd.DataFrame(df_data)
                        df = df.sort_values('Date').reset_index(drop=True)
                        
                        self.logger.info(f"Fetched {len(df)} days of Alpaca data for {ticker}")
                        return df
                    
                # Don't log 404 as warning - it's expected for some tickers
                if response.status != 404:
                    self.logger.warning(f"Alpaca API error for {ticker}: {response.status}")
                return None
                    
        except Exception as e:
            self.logger.error(f"Error fetching Alpaca data for {ticker}: {str(e)}")
            return None

    async def _fetch_alpha_vantage_data(self, ticker: str, lookback_days: int) -> Optional[pd.DataFrame]:
        """Fetch historical data from Alpha Vantage API"""
        
        try:
            await self._ensure_session()
            if self.session is None:
                return None
                
            url = "https://www.alphavantage.co/query"
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': ticker,
                'apikey': self.alpha_vantage_key,
                'outputsize': 'full' if lookback_days > 100 else 'compact'
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if 'Error Message' in data or 'Note' in data:
                        return None
                    
                    time_series = data.get('Time Series (Daily)', {})
                    if not time_series:
                        return None
                    
                    df_data = []
                    for date, values in time_series.items():
                        df_data.append({
                            'Date': pd.to_datetime(date),
                            'Open': float(values['1. open']),
                            'High': float(values['2. high']),
                            'Low': float(values['3. low']),
                            'Close': float(values['4. close']),
                            'Volume': int(values['5. volume'])
                        })
                    
                    df = pd.DataFrame(df_data)
                    df = df.sort_values('Date').reset_index(drop=True)
                    
                    cutoff_date = datetime.now() - timedelta(days=lookback_days)
                    df = df[df['Date'] >= cutoff_date].reset_index(drop=True)
                    
                    self.logger.info(f"Fetched {len(df)} days of Alpha Vantage data for {ticker}")
                    return df
                    
        except Exception as e:
            self.logger.error(f"Error fetching Alpha Vantage data for {ticker}: {str(e)}")
            return None

    async def _fetch_news_data(self, ticker: str, lookback_days: int) -> List[Dict]:
        """Fetch news data from News API"""
        
        if not self.news_api_key:
            return []
        
        try:
            await self._ensure_session()
            if self.session is None:
                return []
                
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': f'"{ticker}" OR "{ticker} stock" OR "{ticker} shares"',
                'from': start_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 100,
                'apiKey': self.news_api_key
            }
            
            all_articles = []
            page = 1
            
            while page <= 3:  # Limit to 3 pages (300 articles max)
                params['page'] = page
                
                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if data.get('status') == 'ok' and 'articles' in data:
                            articles = data['articles']
                            if not articles:
                                break
                            
                            for article in articles:
                                processed_article = {
                                    'title': article.get('title', ''),
                                    'description': article.get('description', ''),
                                    'url': article.get('url', ''),
                                    'publishedAt': article.get('publishedAt', ''),
                                    'source': article.get('source', {}).get('name', ''),
                                    'sentiment_score': self._calculate_sentiment(
                                        f"{article.get('title', '')} {article.get('description', '')}"
                                    )
                                }
                                all_articles.append(processed_article)
                            
                            page += 1
                        else:
                            break
                    else:
                        break
                
                await asyncio.sleep(0.1)
            
            self.logger.info(f"Fetched {len(all_articles)} news articles for {ticker}")
            return all_articles
            
        except Exception as e:
            self.logger.error(f"Error fetching news data for {ticker}: {str(e)}")
            return []

    def _calculate_sentiment(self, text: str) -> float:
        """Calculate sentiment score using TextBlob"""
        try:
            if not text or len(text.strip()) < 10:
                return 0.0
            
            blob = TextBlob(text)
            return blob.sentiment.polarity
        except:
            return 0.0

    async def _fetch_market_data(self, ticker: str) -> Dict:
        """Fetch current market data"""
        
        if not self.alpha_vantage_key:
            return self._get_placeholder_market_data()
        
        try:
            await self._ensure_session()
            if self.session is None:
                return self._get_placeholder_market_data()
                
            url = "https://www.alphavantage.co/query"
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': ticker,
                'apikey': self.alpha_vantage_key
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if 'Global Quote' in data:
                        quote = data['Global Quote']
                        return {
                            'current_price': float(quote.get('05. price', 0)),
                            'change': float(quote.get('09. change', 0)),
                            'change_percent': quote.get('10. change percent', '0%'),
                            'volume': int(quote.get('06. volume', 0)),
                            'high': float(quote.get('03. high', 0)),
                            'low': float(quote.get('04. low', 0)),
                            'open': float(quote.get('02. open', 0))
                        }
                    
                return self._get_placeholder_market_data()
                    
        except Exception as e:
            self.logger.error(f"Error fetching market data for {ticker}: {str(e)}")
            return self._get_placeholder_market_data()

    def _calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate technical indicators"""
        
        if df is None or len(df) < 20:
            return self._get_placeholder_technical_indicators()
        
        try:
            indicators = {}
            
            # RSI
            indicators['rsi'] = self._calculate_rsi(df['Close'])
            
            # MACD
            macd_data = self._calculate_macd(df['Close'])
            indicators['macd'] = macd_data['macd']
            indicators['macd_signal'] = macd_data['signal']
            indicators['macd_histogram'] = macd_data['histogram']
            
            # Bollinger Bands
            bb_data = self._calculate_bollinger_bands(df['Close'])
            indicators['bb_upper'] = bb_data['upper']
            indicators['bb_middle'] = bb_data['middle']
            indicators['bb_lower'] = bb_data['lower']
            indicators['bb_width'] = bb_data['width']
            
            # Moving Averages
            indicators['sma_20'] = df['Close'].rolling(window=20).mean().iloc[-1]
            indicators['sma_50'] = df['Close'].rolling(window=50).mean().iloc[-1]
            indicators['ema_12'] = df['Close'].ewm(span=12).mean().iloc[-1]
            indicators['ema_26'] = df['Close'].ewm(span=26).mean().iloc[-1]
            
            # Volume
            indicators['volume_sma'] = df['Volume'].rolling(window=20).mean().iloc[-1]
            indicators['volume_ratio'] = df['Volume'].iloc[-1] / indicators['volume_sma'] if indicators['volume_sma'] > 0 else 1
            
            # Price momentum
            indicators['price_momentum'] = (df['Close'].iloc[-1] / df['Close'].iloc[-5] - 1) * 100 if len(df) >= 5 else 0
            
            return indicators
            
        except Exception as e:
            self.logger.error(f"Error calculating technical indicators: {str(e)}")
            return self._get_placeholder_technical_indicators()

    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI"""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50
        except:
            return 50

    def _calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
        """Calculate MACD"""
        try:
            ema_fast = prices.ewm(span=fast).mean()
            ema_slow = prices.ewm(span=slow).mean()
            macd = ema_fast - ema_slow
            signal_line = macd.ewm(span=signal).mean()
            histogram = macd - signal_line
            
            return {
                'macd': macd.iloc[-1] if not pd.isna(macd.iloc[-1]) else 0,
                'signal': signal_line.iloc[-1] if not pd.isna(signal_line.iloc[-1]) else 0,
                'histogram': histogram.iloc[-1] if not pd.isna(histogram.iloc[-1]) else 0
            }
        except:
            return {'macd': 0, 'signal': 0, 'histogram': 0}

    def _calculate_bollinger_bands(self, prices: pd.Series, period: int = 20, std_dev: int = 2) -> Dict:
        """Calculate Bollinger Bands"""
        try:
            sma = prices.rolling(window=period).mean()
            std = prices.rolling(window=period).std()
            upper = sma + (std * std_dev)
            lower = sma - (std * std_dev)
            width = (upper - lower) / sma
            
            return {
                'upper': upper.iloc[-1] if not pd.isna(upper.iloc[-1]) else prices.iloc[-1],
                'middle': sma.iloc[-1] if not pd.isna(sma.iloc[-1]) else prices.iloc[-1],
                'lower': lower.iloc[-1] if not pd.isna(lower.iloc[-1]) else prices.iloc[-1],
                'width': width.iloc[-1] if not pd.isna(width.iloc[-1]) else 0
            }
        except:
            return {'upper': 0, 'middle': 0, 'lower': 0, 'width': 0}

    def _analyze_sentiment(self, news_data: List[Dict], historical_data: pd.DataFrame) -> Dict:
        """Analyze sentiment from news and market data"""
        
        try:
            # News sentiment
            if news_data:
                sentiments = [article['sentiment_score'] for article in news_data if 'sentiment_score' in article]
                overall_sentiment = np.mean(sentiments) if sentiments else 0
                
                positive_count = sum(1 for s in sentiments if s > 0.1)
                negative_count = sum(1 for s in sentiments if s < -0.1)
                neutral_count = len(sentiments) - positive_count - negative_count
                
                # Recent sentiment (last 7 days)
                recent_articles = [article for article in news_data 
                                 if 'publishedAt' in article and 
                                 datetime.fromisoformat(article['publishedAt'].replace('Z', '+00:00')) > 
                                 datetime.now() - timedelta(days=7)]
                
                recent_sentiments = [article['sentiment_score'] for article in recent_articles 
                                   if 'sentiment_score' in article]
                recent_sentiment = np.mean(recent_sentiments) if recent_sentiments else overall_sentiment
            else:
                overall_sentiment = 0
                recent_sentiment = 0
                positive_count = negative_count = neutral_count = 0
            
            # Market sentiment
            if historical_data is not None and len(historical_data) >= 20:
                price_momentum = (historical_data['Close'].iloc[-1] / historical_data['Close'].iloc[-5] - 1) * 100 if len(historical_data) >= 5 else 0
                returns = historical_data['Close'].pct_change().dropna()
                volatility = returns.std() * np.sqrt(252) * 100
                
                # Trend strength
                x = np.arange(len(historical_data))
                y = historical_data['Close'].values
                slope = np.polyfit(x, y, 1)[0]
                trend_strength = slope / historical_data['Close'].mean() * 100
            else:
                price_momentum = volatility = trend_strength = 0
            
            return {
                'news_sentiment': {
                    'overall': overall_sentiment,
                    'recent': recent_sentiment,
                    'distribution': {
                        'positive': positive_count,
                        'negative': negative_count,
                        'neutral': neutral_count,
                        'total': len(news_data)
                    }
                },
                'market_sentiment': {
                    'price_momentum': price_momentum,
                    'volatility': volatility,
                    'trend_strength': trend_strength,
                    'trend_direction': 'up' if trend_strength > 0.1 else 'down' if trend_strength < -0.1 else 'sideways'
                },
                'combined_sentiment': (overall_sentiment * 0.6 + np.tanh(price_momentum / 10) * 0.4)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing sentiment: {str(e)}")
            return self._get_placeholder_sentiment()

    def _generate_trading_insights(self, ticker: str, historical_data: pd.DataFrame, 
                                 technical_indicators: Dict, sentiment_analysis: Dict, 
                                 market_data: Dict) -> Dict:
        """Generate trading insights and suggestions"""
        
        try:
            insights = {
                'overall_signal': 'neutral',
                'confidence': 0.5,
                'key_factors': [],
                'suggestions': [],
                'risks': [],
                'opportunities': []
            }
            
            # Analyze technical indicators
            tech_signals = []
            
            # RSI analysis
            rsi = technical_indicators.get('rsi', 50)
            if rsi > 70:
                tech_signals.append(('bearish', 'RSI indicates overbought conditions'))
            elif rsi < 30:
                tech_signals.append(('bullish', 'RSI indicates oversold conditions'))
            
            # MACD analysis
            macd = technical_indicators.get('macd', 0)
            macd_signal = technical_indicators.get('macd_signal', 0)
            if macd > macd_signal and macd > 0:
                tech_signals.append(('bullish', 'MACD shows positive momentum'))
            elif macd < macd_signal and macd < 0:
                tech_signals.append(('bearish', 'MACD shows negative momentum'))
            
            # Moving averages
            sma_20 = technical_indicators.get('sma_20', 0)
            sma_50 = technical_indicators.get('sma_50', 0)
            current_price = market_data.get('current_price', 0)
            
            if current_price > sma_20 > sma_50:
                tech_signals.append(('bullish', 'Price above both moving averages'))
            elif current_price < sma_20 < sma_50:
                tech_signals.append(('bearish', 'Price below both moving averages'))
            
            # Bollinger Bands
            bb_upper = technical_indicators.get('bb_upper', 0)
            bb_lower = technical_indicators.get('bb_lower', 0)
            if current_price > bb_upper:
                tech_signals.append(('bearish', 'Price above upper Bollinger Band'))
            elif current_price < bb_lower:
                tech_signals.append(('bullish', 'Price below lower Bollinger Band'))
            
            # Sentiment analysis
            sentiment = sentiment_analysis.get('combined_sentiment', 0)
            if sentiment > 0.2:
                tech_signals.append(('bullish', 'Positive sentiment trend'))
            elif sentiment < -0.2:
                tech_signals.append(('bearish', 'Negative sentiment trend'))
            
            # Determine overall signal
            bullish_count = sum(1 for signal, _ in tech_signals if signal == 'bullish')
            bearish_count = sum(1 for signal, _ in tech_signals if signal == 'bearish')
            
            if bullish_count > bearish_count + 1:
                insights['overall_signal'] = 'bullish'
            elif bearish_count > bullish_count + 1:
                insights['overall_signal'] = 'bearish'
            else:
                insights['overall_signal'] = 'neutral'
            
            # Generate suggestions
            if insights['overall_signal'] == 'bullish':
                insights['suggestions'].append("Consider buying on pullbacks to support levels")
                insights['suggestions'].append("Set stop-loss below recent support")
                insights['opportunities'].append("Potential upside based on technical and sentiment analysis")
            elif insights['overall_signal'] == 'bearish':
                insights['suggestions'].append("Consider selling on rallies to resistance levels")
                insights['suggestions'].append("Set stop-loss above recent resistance")
                insights['risks'].append("Downward pressure from technical and sentiment indicators")
            else:
                insights['suggestions'].append("Monitor for clearer directional signals")
                insights['suggestions'].append("Consider range-bound trading strategies")
            
            # Add specific insights
            insights['key_factors'] = [desc for _, desc in tech_signals[:5]]  # Top 5 factors
            
            # Calculate confidence based on signal strength
            total_signals = len(tech_signals)
            if total_signals > 0:
                signal_strength = abs(bullish_count - bearish_count) / total_signals
                insights['confidence'] = min(0.9, 0.5 + signal_strength * 0.4)
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Error generating trading insights: {str(e)}")
            return {
                'overall_signal': 'neutral',
                'confidence': 0.5,
                'key_factors': ['Insufficient data for analysis'],
                'suggestions': ['Gather more data for better analysis'],
                'risks': [],
                'opportunities': []
            }

    def _assess_data_quality(self, historical_data: pd.DataFrame, news_data: List[Dict]) -> Dict:
        """Assess the quality of collected data"""
        
        try:
            quality_score = 0.5  # Base score
            factors = []
            
            # Historical data quality
            if historical_data is not None and len(historical_data) >= 30:
                quality_score += 0.3
                factors.append("Sufficient historical data (30+ days)")
            elif historical_data is not None and len(historical_data) >= 10:
                quality_score += 0.2
                factors.append("Limited historical data (10+ days)")
            else:
                factors.append("Insufficient historical data")
            
            # News data quality
            if len(news_data) >= 20:
                quality_score += 0.2
                factors.append("Good news coverage (20+ articles)")
            elif len(news_data) >= 5:
                quality_score += 0.1
                factors.append("Limited news coverage (5+ articles)")
            else:
                factors.append("Minimal news coverage")
            
            # Data recency
            if news_data:
                latest_article = max(news_data, key=lambda x: x.get('publishedAt', ''))
                if 'publishedAt' in latest_article:
                    try:
                        latest_date = datetime.fromisoformat(latest_article['publishedAt'].replace('Z', '+00:00'))
                        days_old = (datetime.now() - latest_date).days
                        
                        if days_old <= 1:
                            quality_score += 0.1
                            factors.append("Recent news data (within 1 day)")
                        elif days_old <= 3:
                            quality_score += 0.05
                            factors.append("Recent news data (within 3 days)")
                        else:
                            factors.append("News data may be outdated")
                    except:
                        factors.append("Unable to assess news recency")
            
            return {
                'overall_score': min(1.0, quality_score),
                'factors': factors,
                'grade': 'A' if quality_score >= 0.8 else 'B' if quality_score >= 0.6 else 'C' if quality_score >= 0.4 else 'D'
            }
            
        except Exception as e:
            self.logger.error(f"Error assessing data quality: {str(e)}")
            return {
                'overall_score': 0.3,
                'factors': ['Error assessing data quality'],
                'grade': 'F'
            }

    def _get_placeholder_analysis(self, ticker: str) -> Dict:
        """Get placeholder analysis when data is unavailable"""
        return {
            'ticker': ticker,
            'timestamp': datetime.now().isoformat(),
            'market_data': self._get_placeholder_market_data(),
            'technical_indicators': self._get_placeholder_technical_indicators(),
            'sentiment_analysis': self._get_placeholder_sentiment(),
            'trading_insights': {
                'overall_signal': 'neutral',
                'confidence': 0.3,
                'key_factors': ['Limited data available'],
                'suggestions': ['Configure API keys for better analysis'],
                'risks': ['Analysis based on limited data'],
                'opportunities': []
            },
            'data_sources': {
                'alpaca_available': False,
                'news_api_available': False,
                'alpha_vantage_available': False
            },
            'data_quality': {
                'overall_score': 0.2,
                'factors': ['No API data available'],
                'grade': 'F'
            }
        }

    def _get_placeholder_market_data(self) -> Dict:
        """Get placeholder market data"""
        return {
            'current_price': 100.0,
            'change': 0.0,
            'change_percent': '0%',
            'volume': 1000000,
            'high': 101.0,
            'low': 99.0,
            'open': 100.0
        }

    def _get_placeholder_technical_indicators(self) -> Dict:
        """Get placeholder technical indicators"""
        return {
            'rsi': 50.0,
            'macd': 0.0,
            'macd_signal': 0.0,
            'macd_histogram': 0.0,
            'bb_upper': 105.0,
            'bb_middle': 100.0,
            'bb_lower': 95.0,
            'bb_width': 0.1,
            'sma_20': 100.0,
            'sma_50': 100.0,
            'ema_12': 100.0,
            'ema_26': 100.0,
            'volume_sma': 1000000,
            'volume_ratio': 1.0,
            'price_momentum': 0.0
        }

    def _get_placeholder_sentiment(self) -> Dict:
        """Get placeholder sentiment analysis"""
        return {
            'news_sentiment': {
                'overall': 0,
                'recent': 0,
                'distribution': {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
            },
            'market_sentiment': {
                'price_momentum': 0,
                'volatility': 0,
                'trend_strength': 0,
                'trend_direction': 'sideways'
            },
            'combined_sentiment': 0
        }

# Initialize enhanced data pipeline
def initialize_enhanced_data_pipeline():
    """Initialize and return enhanced data pipeline instance"""
    return EnhancedDataPipeline() 