"""
Data Source Manager for Trading Platform
Handles multiple data sources with Supabase as primary and fallback mechanisms
"""

import pandas as pd
import yfinance as yf
import requests
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Tuple
import sys

# Add Python_RL directory to path for config import
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Python_RL'))
from config import Config
from utils.supabase_service import SupabaseService

logger = logging.getLogger(__name__)

class DataSourceManager:
    """Manages multiple data sources with Supabase as primary source"""
    
    def __init__(self):
        self.alpha_vantage_key = Config.ALPHA_VANTAGE_API_KEY
        self.supabase = SupabaseService()
        self.csv_data_cache = {}
        self.yfinance_cache = {}
        self.cache_duration = timedelta(minutes=15)  # Cache for 15 minutes
        
        # Load CSV datasets as fallback
        self._load_csv_datasets()
    
    def _load_csv_datasets(self):
        """Load CSV datasets into memory as fallback"""
        try:
            # Get the correct path to CSV files
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(script_dir)
            python_rl_dir = os.path.join(project_root, 'Python_RL')
            
            # Load AAPL.csv (comprehensive historical data)
            aapl_path = os.path.join(python_rl_dir, 'AAPL.csv')
            if os.path.exists(aapl_path):
                self.aapl_data = pd.read_csv(aapl_path)
                self.aapl_data['Date'] = pd.to_datetime(self.aapl_data['Date'])
                self.aapl_data.set_index('Date', inplace=True)
                logger.info(f"Loaded AAPL.csv with {len(self.aapl_data)} records as fallback")
            else:
                self.aapl_data = None
                logger.warning(f"AAPL.csv not found at {aapl_path}")
            
            # Load stocks.csv (recent multi-stock data)
            stocks_path = os.path.join(python_rl_dir, 'stocks.csv')
            if os.path.exists(stocks_path):
                self.stocks_data = pd.read_csv(stocks_path)
                self.stocks_data['Date'] = pd.to_datetime(self.stocks_data['Date'])
                logger.info(f"Loaded stocks.csv with {len(self.stocks_data)} records as fallback")
            else:
                self.stocks_data = None
                logger.warning(f"stocks.csv not found at {stocks_path}")
                
        except Exception as e:
            logger.error(f"Error loading CSV datasets: {str(e)}")
            self.aapl_data = None
            self.stocks_data = None
    
    def get_stock_data(self, ticker: str, period: str = "1y", interval: str = "1d") -> Dict:
        """
        Get stock data from multiple sources with Supabase as primary
        Returns: Dict with historical_data (DataFrame) and metadata
        """
        ticker = ticker.upper()
        
        # Try Supabase first (primary source)
        supabase_data = self._get_supabase_data(ticker)
        if supabase_data is not None:
            return {
                'ticker': ticker,
                'historical_data': supabase_data,
                'data_source': 'Supabase',
                'timestamp': datetime.now().isoformat(),
                'period': period,
                'interval': interval
            }
        
        # Try CSV data as fallback (fastest)
        csv_data = self._get_csv_data(ticker)
        if csv_data is not None:
            return {
                'ticker': ticker,
                'historical_data': csv_data,
                'data_source': 'CSV',
                'timestamp': datetime.now().isoformat(),
                'period': period,
                'interval': interval
            }
        
        # Try yfinance (reliable, no rate limits)
        yf_data = self._get_yfinance_data(ticker, period)
        if yf_data is not None:
            return {
                'ticker': ticker,
                'historical_data': yf_data,
                'data_source': 'Yahoo Finance',
                'timestamp': datetime.now().isoformat(),
                'period': period,
                'interval': interval
            }
        
        # Try Alpha Vantage (rate limited)
        av_data = self._get_alpha_vantage_data(ticker)
        if av_data is not None:
            return {
                'ticker': ticker,
                'historical_data': av_data,
                'data_source': 'Alpha Vantage',
                'timestamp': datetime.now().isoformat(),
                'period': period,
                'interval': interval
            }
        
        # Fallback to mock data
        logger.warning(f"No data available for {ticker}, using mock data")
        return self._get_mock_data(ticker)
    
    def _get_supabase_data(self, ticker: str) -> Optional[pd.DataFrame]:
        """Get stock data from Supabase"""
        if not self.supabase.is_enabled():
            logger.warning("Supabase not enabled, skipping Supabase data source")
            return None
            
        try:
            # Get all records for this ticker
            response = self.supabase.client.table("stocks").select("*").eq("ticker", ticker).order("date").execute()
            
            if not response.data:
                logger.warning(f"No data found in Supabase for {ticker}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(response.data)
            
            # Convert date column
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            
            # Rename columns to match expected format
            column_mapping = {
                'open': 'Open',
                'high': 'High', 
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            }
            df = df.rename(columns=column_mapping)
            
            logger.info(f"Retrieved {len(df)} records for {ticker} from Supabase")
            return df
            
        except Exception as e:
            logger.error(f"Error getting data from Supabase for {ticker}: {str(e)}")
            return None

    def _get_csv_data(self, ticker: str) -> Optional[pd.DataFrame]:
        """Get stock data from CSV files (fallback)"""
        # Check cache first
        cache_key = f"csv_{ticker}"
        if cache_key in self.csv_data_cache:
            cache_time, data = self.csv_data_cache[cache_key]
            if datetime.now() - cache_time < self.cache_duration:
                return data
        
        try:
            if ticker == 'AAPL' and self.aapl_data is not None:
                data = self.aapl_data.copy()
                self.csv_data_cache[cache_key] = (datetime.now(), data)
                return data
            
            # For other tickers, try to find CSV files
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(script_dir)
            datasets_dir = os.path.join(project_root, 'Datasets')
            
            # Map tickers to possible filenames
            ticker_files = {
                'MSFT': 'MSFT.csv.xls',
                'GOOGL': 'Google.csv.xls', 
                'NVDA': 'Nividia.csv',
                'TSLA': 'TSLA.csv'  # Add if available
            }
            
            if ticker in ticker_files:
                file_path = os.path.join(datasets_dir, ticker_files[ticker])
                if os.path.exists(file_path):
                    df = pd.read_csv(file_path)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df.set_index('Date', inplace=True)
                    self.csv_data_cache[cache_key] = (datetime.now(), df)
                    return df
            
            return None
            
        except Exception as e:
            logger.error(f"Error loading CSV data for {ticker}: {str(e)}")
            return None

    def _get_yfinance_data(self, ticker: str, period: str) -> Optional[pd.DataFrame]:
        """Get stock data from Yahoo Finance"""
        # Check cache first
        cache_key = f"yf_{ticker}_{period}"
        if cache_key in self.yfinance_cache:
            cache_time, data = self.yfinance_cache[cache_key]
            if datetime.now() - cache_time < self.cache_duration:
                return data
        
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period=period)
            
            if data.empty:
                return None
            
            self.yfinance_cache[cache_key] = (datetime.now(), data)
            return data
            
        except Exception as e:
            logger.error(f"Error getting Yahoo Finance data for {ticker}: {str(e)}")
            return None

    def _get_alpha_vantage_data(self, ticker: str) -> Optional[pd.DataFrame]:
        """Get stock data from Alpha Vantage"""
        if not self.alpha_vantage_key or self.alpha_vantage_key == "your-alpha-vantage-api-key":
            return None
            
        try:
            url = f"https://www.alphavantage.co/query"
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': ticker,
                'apikey': self.alpha_vantage_key,
                'outputsize': 'full'
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'Time Series (Daily)' not in data:
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame.from_dict(data['Time Series (Daily)'], orient='index')
            df.index = pd.to_datetime(df.index)
            
            # Rename columns
            column_mapping = {
                '1. open': 'Open',
                '2. high': 'High',
                '3. low': 'Low', 
                '4. close': 'Close',
                '5. volume': 'Volume'
            }
            df = df.rename(columns=column_mapping)
            
            # Convert to numeric
            for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting Alpha Vantage data for {ticker}: {str(e)}")
            return None

    def _get_mock_data(self, ticker: str) -> Dict:
        """Generate mock data for testing"""
        dates = pd.date_range(start='2020-01-01', end='2024-01-01', freq='D')
        mock_data = pd.DataFrame({
            'Open': [100 + i * 0.1 for i in range(len(dates))],
            'High': [105 + i * 0.1 for i in range(len(dates))],
            'Low': [95 + i * 0.1 for i in range(len(dates))],
            'Close': [102 + i * 0.1 for i in range(len(dates))],
            'Volume': [1000000 + i * 1000 for i in range(len(dates))]
        }, index=dates)
        
        return {
            'ticker': ticker,
            'historical_data': mock_data,
            'data_source': 'Mock Data',
            'timestamp': datetime.now().isoformat(),
            'period': '1y',
            'interval': '1d'
        }
    
    def get_real_time_quote(self, ticker: str) -> Optional[Dict]:
        """Get real-time quote from multiple sources"""
        ticker = ticker.upper()
        
        # Try Alpha Vantage first
        if self.alpha_vantage_key:
            try:
                url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={ticker}&apikey={self.alpha_vantage_key}'
                response = requests.get(url)
                data = response.json()
                
                if 'Global Quote' in data and data['Global Quote']:
                    quote = data['Global Quote']
                    return {
                        'ticker': ticker,
                        'price': float(quote.get('05. price', 0)),
                        'change': float(quote.get('09. change', 0)),
                        'change_percent': quote.get('10. change percent', '0%'),
                        'volume': int(quote.get('06. volume', 0)),
                        'data_source': 'Alpha Vantage'
                    }
            except Exception as e:
                logger.error(f"Error getting Alpha Vantage quote for {ticker}: {str(e)}")
        
        # Try yfinance as fallback
        try:
            ticker_obj = yf.Ticker(ticker)
            info = ticker_obj.info
            hist = ticker_obj.history(period="1d")
            
            if not hist.empty:
                current_price = hist['Close'].iloc[-1]
                prev_close = info.get('previousClose', current_price)
                change = current_price - prev_close
                change_percent = (change / prev_close) * 100 if prev_close else 0
                
                return {
                    'ticker': ticker,
                    'price': current_price,
                    'change': change,
                    'change_percent': f"{change_percent:.2f}%",
                    'volume': int(hist['Volume'].iloc[-1]) if 'Volume' in hist.columns else 0,
                    'data_source': 'Yahoo Finance'
                }
        except Exception as e:
            logger.error(f"Error getting yfinance quote for {ticker}: {str(e)}")
        
        return None
    
    def get_available_tickers(self) -> List[str]:
        """Get list of available tickers from CSV data"""
        tickers = []
        
        # Add tickers from stocks.csv
        if self.stocks_data is not None:
            tickers.extend(self.stocks_data['Ticker'].unique().tolist())
        
        # Add AAPL if available
        if self.aapl_data is not None:
            tickers.append('AAPL')
        
        # Add default supported tickers
        default_tickers = ['MSFT', 'AAPL', 'TSLA', 'VOO', 'GOOGL', 'AMZN', 'NVDA', 'META']
        tickers.extend([t for t in default_tickers if t not in tickers])
        
        return list(set(tickers))  # Remove duplicates
    
    def get_technical_indicators(self, ticker: str) -> Dict:
        """Get technical indicators for a ticker"""
        try:
            # Get historical data
            data = self.get_stock_data(ticker)
            if data is None or data['historical_data'].empty:
                return {}
            
            df = data['historical_data']
            
            # Calculate basic technical indicators
            indicators = {}
            
            # RSI
            if len(df) >= 14:
                delta = df['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                indicators['rsi'] = 100 - (100 / (1 + rs)).iloc[-1]
            
            # Moving averages
            indicators['sma_20'] = df['Close'].rolling(window=20).mean().iloc[-1]
            indicators['sma_50'] = df['Close'].rolling(window=50).mean().iloc[-1]
            
            # Bollinger Bands
            if len(df) >= 20:
                sma_20 = df['Close'].rolling(window=20).mean()
                std_20 = df['Close'].rolling(window=20).std()
                indicators['bb_upper'] = sma_20 + (std_20 * 2)
                indicators['bb_lower'] = sma_20 - (std_20 * 2)
                indicators['bb_middle'] = sma_20.iloc[-1]
                indicators['bb_upper'] = indicators['bb_upper'].iloc[-1]
                indicators['bb_lower'] = indicators['bb_lower'].iloc[-1]
            
            # MACD
            if len(df) >= 26:
                ema_12 = df['Close'].ewm(span=12).mean()
                ema_26 = df['Close'].ewm(span=26).mean()
                indicators['macd'] = ema_12.iloc[-1] - ema_26.iloc[-1]
                indicators['macd_signal'] = (ema_12 - ema_26).ewm(span=9).mean().iloc[-1]
            
            return indicators
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators for {ticker}: {str(e)}")
            return {} 