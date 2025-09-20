"""
Enhanced FactSet Client
Comprehensive FactSet API integration with official FactSet SDK authentication
"""

import asyncio
import aiohttp
import json
import time
import os
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
import sys

# Add Python_RL directory to path for config import
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Python_RL'))
import config

# Add parent directory to path for utils imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from utils.logger import get_logger
from utils.cache_manager import cache_market_data, get_cached_market_data

# Import official FactSet SDK
try:
    from fds.sdk.utils.authentication import ConfidentialClient
    from urllib3 import Retry
    FACTSET_SDK_AVAILABLE = True
except ImportError:
    ConfidentialClient = None
    Retry = None
    FACTSET_SDK_AVAILABLE = False
    logging.warning("FactSet SDK not installed. Please install fds.sdk.utils")

# Import Gemini for summary generation and web/news analysis
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    genai = None
    GEMINI_AVAILABLE = False
    logging.warning("Google Gemini not installed. Please install google-generativeai")

class FactSetClient:
    """Enhanced FactSet API client with official SDK authentication and comprehensive endpoints"""
    
    def __init__(self, username: Optional[str] = None, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.logger = get_logger(__name__)
        
        # Use config values if not provided - NO HARDCODED VALUES
        self.username = username or getattr(config.Config, 'FACTSET_USERNAME')
        self.client_id = getattr(config.Config, 'FACTSET_CLIENT_ID')
        self.base_url = base_url or getattr(config.Config, 'FACTSET_BASE_URL', 'https://api.factset.com')
        
        # Load FactSet configuration from JSON file if needed
        self._load_factset_config()
        
        # Official FactSet SDK client
        self.confidential_client = None
        self.access_token = None
        self.token_expires_at = None
        
        # API endpoints based on YAML specs - UPDATED FOR AVAILABLE APIS
        self.endpoints = {
            # AVAILABLE APIs (user has permission)
            'overview_report_builder': 'https://api.factset.com/report/overview/v1',  # Correct base URL
            'nlp': 'https://api.factset.com/cognitive/nlp/v1',
            
            # COMMENTED OUT - APIs requiring additional permissions
            # 'ma': 'https://api.factset.com/content/factset-mergers-acquisitions/v1',
            # 'estimates': 'https://api.factset.com/content/factset-estimates/v2',
            # 'fundamentals': 'https://api.factset.com/content/factset-fundamentals/v2',
            # 'tick_history': 'https://api-sandbox.factset.com'
        }
        
        # Session for HTTP requests
        self.session = None
        
        # Initialize Gemini for summary generation and web/news analysis
        self.gemini_model = None
        self._initialize_gemini()
        
        self.logger.info("FactSet client initialized with Overview Report Builder and NLP APIs + Gemini integration")
    
    def _load_factset_config(self):
        """Load FactSet configuration from JSON file or environment variables"""
        try:
            # Check if FACTSET_API_KEY points to a config file
            config_file = getattr(config.Config, 'FACTSET_API_KEY', None)
            
            if config_file and config_file.endswith('.json'):
                import json
                with open(config_file, 'r') as f:
                    factset_config = json.load(f)
                
                # Update configuration from JSON file
                self.client_id = factset_config.get('clientId', self.client_id)
                self.jwk_kid = factset_config.get('jwk', {}).get('kid', getattr(config.Config, 'FACTSET_JWK_KID'))
                self.jwk_data = factset_config.get('jwk', {})
                self.well_known_uri = factset_config.get('wellKnownUri', 'https://auth.factset.com/.well-known/openid-configuration')
                
                self.logger.info(f"FactSet configuration loaded from {config_file}")
            else:
                # Use environment variables
                self.jwk_kid = getattr(config.Config, 'FACTSET_JWK_KID')
                self.jwk_data = {}
                self.well_known_uri = 'https://auth.factset.com/.well-known/openid-configuration'
                
                if self.jwk_kid:
                    self.logger.info("FactSet configuration loaded from environment variables")
                else:
                    self.logger.warning("FactSet JWK KID not configured")
                
        except Exception as e:
            self.logger.warning(f"Failed to load FactSet configuration: {str(e)}")
            # Use fallback values
            self.jwk_kid = getattr(config.Config, 'FACTSET_JWK_KID')
            self.jwk_data = {}
            self.well_known_uri = 'https://auth.factset.com/.well-known/openid-configuration'

    def _initialize_gemini(self):
        """Initialize Google Gemini for summary generation and web/news analysis"""
        try:
            # Try to get Gemini API key from environment variables
            gemini_api_key = os.getenv('GEMINI_API_KEY') or getattr(config.Config, 'GEMINI_API_KEY', None)
            
            if GEMINI_AVAILABLE and gemini_api_key:
                genai.configure(api_key=gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-pro')
                self.logger.info("Google Gemini client initialized successfully for summary generation and web/news analysis")
            else:
                self.logger.warning("Google Gemini not available - will use basic text processing")
        except Exception as e:
            self.logger.warning(f"Failed to initialize Google Gemini: {str(e)}")
            self.gemini_model = None

    async def analyze_news_sentiment(self, ticker: str, news_count: int = 10) -> Dict[str, Any]:
        """
        Analyze news sentiment for a ticker using Gemini web search capabilities
        
        Args:
            ticker: Stock ticker symbol
            news_count: Number of news articles to analyze
        
        Returns:
            Dict containing news sentiment analysis
        """
        try:
            if not self.gemini_model:
                return {'error': 'Gemini not available', 'fallback': 'News analysis not available'}
            
            # Create a comprehensive news analysis prompt
            prompt = f"""
            Please analyze the latest news and sentiment for {ticker} stock. 
            Focus on the most recent financial news, earnings reports, analyst ratings, and market sentiment.
            
            Please provide:
            1. A sentiment score (-1 to 1, where -1 is very negative, 0 is neutral, 1 is very positive)
            2. Key news headlines and their impact
            3. Analyst ratings and price targets
            4. Market sentiment summary
            5. Risk factors mentioned
            6. Growth opportunities identified
            
            Format the response as JSON with keys: sentiment_score, headlines, analyst_ratings, market_sentiment, risks, opportunities
            
            Focus on the most recent and relevant information for {ticker}.
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            if response.text:
                try:
                    # Try to parse as JSON
                    sentiment_data = json.loads(response.text)
                    return {
                        'status': 'success',
                        'source': 'gemini_news_analysis',
                        'ticker': ticker,
                        'data': sentiment_data
                    }
                except json.JSONDecodeError:
                    # If not JSON, return as plain text
                    return {
                        'status': 'success',
                        'source': 'gemini_news_analysis',
                        'ticker': ticker,
                        'data': {
                            'sentiment_score': 0.0,
                            'headlines': [],
                            'analyst_ratings': [],
                            'market_sentiment': response.text,
                            'risks': [],
                            'opportunities': []
                        }
                    }
            else:
                return {'error': 'No response from Gemini'}
                
        except Exception as e:
            self.logger.error(f"Error analyzing news sentiment: {str(e)}")
            return {'error': str(e)}

    async def get_web_summary(self, query: str, context: str = "financial analysis") -> Dict[str, Any]:
        """
        Get web summary for a specific query using Gemini
        
        Args:
            query: Search query
            context: Context for the search
        
        Returns:
            Dict containing web summary
        """
        try:
            if not self.gemini_model:
                return {'error': 'Gemini not available', 'fallback': query[:500] + '...'}
            
            prompt = f"""
            Please search and provide a comprehensive summary about: {query}
            
            Context: {context}
            
            Please provide:
            1. A concise headline
            2. A detailed summary (3-4 paragraphs)
            3. Key facts and figures
            4. Recent developments
            5. Implications for investors
            
            Format the response as JSON with keys: headline, summary, key_facts, recent_developments, implications
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            if response.text:
                try:
                    # Try to parse as JSON
                    summary_data = json.loads(response.text)
                    return {
                        'status': 'success',
                        'source': 'gemini_web_summary',
                        'query': query,
                        'data': summary_data
                    }
                except json.JSONDecodeError:
                    # If not JSON, return as plain text
                    return {
                        'status': 'success',
                        'source': 'gemini_web_summary',
                        'query': query,
                        'data': {
                            'headline': f'Summary for: {query}',
                            'summary': response.text,
                            'key_facts': [],
                            'recent_developments': [],
                            'implications': []
                        }
                    }
            else:
                return {'error': 'No response from Gemini'}
                
        except Exception as e:
            self.logger.error(f"Error getting web summary: {str(e)}")
            return {'error': str(e)}

    async def generate_summary_with_gemini(self, text: str, context: str = "financial analysis") -> Dict[str, Any]:
        """
        Generate text summary using Google Gemini instead of FactSet NLP API
        
        Args:
            text: Text to summarize
            context: Context for the summary (e.g., "financial analysis", "earnings call", "news article")
        
        Returns:
            Dict containing summary results
        """
        try:
            if not self.gemini_model:
                return {'error': 'Gemini not available', 'fallback': text[:500] + '...'}
            
            prompt = f"""
            Please provide a comprehensive summary of the following {context} text. 
            Focus on key financial metrics, trends, risks, and opportunities.
            
            Text to summarize:
            {text}
            
            Please provide:
            1. A concise headline (1-2 sentences)
            2. A detailed summary (3-4 paragraphs)
            3. Key financial metrics mentioned
            4. Risk factors identified
            5. Growth opportunities mentioned
            
            Format the response as JSON with keys: headline, summary, metrics, risks, opportunities
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            if response.text:
                try:
                    # Try to parse as JSON
                    summary_data = json.loads(response.text)
                    return {
                        'status': 'success',
                        'source': 'gemini',
                        'data': summary_data
                    }
                except json.JSONDecodeError:
                    # If not JSON, return as plain text
                    return {
                        'status': 'success',
                        'source': 'gemini',
                        'data': {
                            'summary': response.text,
                            'headline': 'AI-generated summary',
                            'metrics': [],
                            'risks': [],
                            'opportunities': []
                        }
                    }
            else:
                return {'error': 'No response from Gemini'}
                
        except Exception as e:
            self.logger.error(f"Error generating summary with Gemini: {str(e)}")
            return {'error': str(e)}

    async def __aenter__(self):
        """Async context manager entry"""
        # Create session if not exists
        if not self.session:
            connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(connector=connector, timeout=timeout)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - ensure proper cleanup"""
        await self.close()

    async def close(self):
        """Close all resources properly"""
        try:
            if self.session and not self.session.closed:
                await self.session.close()
                self.session = None
                self.logger.info("FactSet client session closed properly")
        except Exception as e:
            self.logger.error(f"Error closing FactSet client session: {str(e)}")
        finally:
            # Clear any cached data
            self.access_token = None
            self.token_expires_at = None

    def _initialize_confidential_client(self):
        """Initialize the official FactSet ConfidentialClient with OAuth2 best practices"""
        if not FACTSET_SDK_AVAILABLE:
            raise Exception("FactSet SDK not available. Please install fds.sdk.utils")
        
        try:
            # Use the Ayushmann config file with OAuth2 best practices
            self.confidential_client = ConfidentialClient(
                config_path='Ayushmann-config.json',
                # OAuth2 best practices from FactSet guidelines
                verify_ssl=True,  # Always verify SSL certificates
                retry=Retry(
                    total=3,  # Maximum 3 retries
                    backoff_factor=0.1,  # Exponential backoff
                    status_forcelist=[500, 502, 503, 504]  # Retry on server errors
                )
            )
            self.logger.info("FactSet ConfidentialClient initialized successfully with OAuth2 best practices")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize ConfidentialClient: {str(e)}")
            raise
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test FactSet API connection using official SDK"""
        try:
            self.logger.info("Testing FactSet API connection with official SDK...")
            
            # Initialize confidential client
            if not self.confidential_client:
                self._initialize_confidential_client()
            
            # Get access token using official SDK
            access_token = self.confidential_client.get_access_token()
            
            if access_token:
                # Test with a simple API call
                test_url = "https://api.factset.com/analytics/lookups/v3/currencies"
                headers = {
                    'Authorization': f'Bearer {access_token}',
                    'Accept': 'application/json'
                }
                
                if not self.session:
                    self.session = aiohttp.ClientSession()
                
                async with self.session.get(test_url, headers=headers) as response:
                    if response.status == 200:
                        return {
                            'status': 'success',
                            'message': 'FactSet API connection successful with official SDK',
                            'token_obtained': True,
                            'sdk_version': 'fds.sdk.utils'
                        }
                    else:
                        error_text = await response.text()
                        return {
                            'status': 'error',
                            'message': f'API test failed: {response.status} - {error_text}',
                            'token_obtained': True,
                            'sdk_version': 'fds.sdk.utils'
                        }
            else:
                return {
                    'status': 'error',
                    'message': 'Failed to obtain access token with official SDK',
                    'token_obtained': False
                }
                
        except Exception as e:
            self.logger.error(f"FactSet API connection test failed: {str(e)}")
            return {
                'status': 'error',
                'message': f'Connection test failed: {str(e)}',
                'token_obtained': False
            }
    
    async def _get_access_token(self) -> str:
        """Get access token using official FactSet SDK"""
        try:
            # Initialize confidential client if not already done
            if not self.confidential_client:
                self._initialize_confidential_client()
            
            # Get access token using official SDK
            access_token = self.confidential_client.get_access_token()
            
            if access_token:
                self.access_token = access_token
                # The SDK handles token expiration internally
                self.logger.info("Successfully obtained FactSet access token via official SDK")
                return self.access_token
            else:
                raise Exception("Failed to obtain access token from official SDK")
                
        except Exception as e:
            self.logger.error(f"Error getting access token: {str(e)}")
            raise
    
    async def get_overview_report(self, fsym_id: str, report_type: str = "profile") -> Dict[str, Any]:
        """
        Get company overview report using FactSet Overview Report Builder API
        
        Args:
            fsym_id: FactSet identifier for the company
            report_type: Type of report (profile, current-cap, financial-highlights, key-stats, peer-list)
        
        Returns:
            Dict containing the overview report data
        """
        try:
            # Use GET request with query parameters as per YAML spec
            endpoint = f"{self.endpoints['overview_report_builder']}/{report_type}"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            # Use query parameters instead of POST body
            params = {'id': fsym_id}
            
            async with self.session.get(endpoint, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved {report_type} report for {fsym_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Overview report request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting overview report: {str(e)}")
            return {'error': str(e)}

    async def get_financial_highlights(self, fsym_id: str, actual: int = 4, estimate: int = 1) -> Dict[str, Any]:
        """
        Get financial highlights report using FactSet Overview Report Builder API
        
        Args:
            fsym_id: FactSet identifier for the company
            actual: Number of actual data periods to return (default: 4)
            estimate: Number of estimate data periods to return (default: 1)
        
        Returns:
            Dict containing the financial highlights data
        """
        try:
            endpoint = f"{self.endpoints['overview_report_builder']}/financial-highlights"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            # Use query parameters as per YAML spec
            params = {
                'id': fsym_id,
                'actual': actual,
                'estimate': estimate
            }
            
            async with self.session.get(endpoint, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved financial highlights for {fsym_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Financial highlights request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting financial highlights: {str(e)}")
            return {'error': str(e)}

    async def get_key_stats(self, fsym_id: str) -> Dict[str, Any]:
        """
        Get key statistics using FactSet Overview Report Builder API
        
        Args:
            fsym_id: FactSet identifier for the company
        
        Returns:
            Dict containing key statistics data
        """
        try:
            endpoint = f"{self.endpoints['overview_report_builder']}/key-stats"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            params = {'id': fsym_id}
            
            async with self.session.get(endpoint, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved key stats for {fsym_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Key stats request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting key stats: {str(e)}")
            return {'error': str(e)}

    async def get_current_capitalization(self, fsym_id: str) -> Dict[str, Any]:
        """
        Get current capitalization data using FactSet Overview Report Builder API
        
        Args:
            fsym_id: FactSet identifier for the company
        
        Returns:
            Dict containing current capitalization data
        """
        try:
            endpoint = f"{self.endpoints['overview_report_builder']}/current-cap"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            params = {'id': fsym_id}
            
            async with self.session.get(endpoint, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved current capitalization for {fsym_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Current capitalization request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting current capitalization: {str(e)}")
            return {'error': str(e)}

    async def get_peer_list(self, fsym_id: str, topn: int = 5) -> Dict[str, Any]:
        """
        Get peer list using FactSet Overview Report Builder API
        
        Args:
            fsym_id: FactSet identifier for the company
            topn: Number of peers to return (default: 5)
        
        Returns:
            Dict containing peer list data
        """
        try:
            endpoint = f"{self.endpoints['overview_report_builder']}/peer-list"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            params = {'id': fsym_id, 'topn': topn}
            
            async with self.session.get(endpoint, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved peer list for {fsym_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Peer list request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting peer list: {str(e)}")
            return {'error': str(e)}

    async def get_comprehensive_analysis(self, ticker: str) -> Dict[str, Any]:
        """
        Get comprehensive analysis using available APIs and integrate with quantitative models
        
        Args:
            ticker: Stock ticker symbol
        
        Returns:
            Dict containing comprehensive analysis
        """
        try:
            # Convert ticker to FactSet ID (you may need to implement this)
            fsym_id = ticker  # Placeholder - you'll need to implement ticker to fsym_id conversion
            
            analysis = {
                'ticker': ticker,
                'fsym_id': fsym_id,
                'overview_report': None,
                'financial_highlights': None,
                'key_stats': None,
                'current_capitalization': None,
                'peer_list': None,
                'nlp_analysis': None,
                'quantitative_metrics': None,
                'mathematical_analysis': None,
                'summary': None
            }
            
            # Get all available FactSet data
            overview = await self.get_overview_report(fsym_id)
            if 'error' not in overview:
                analysis['overview_report'] = overview
            
            financial = await self.get_financial_highlights(fsym_id)
            if 'error' not in financial:
                analysis['financial_highlights'] = financial
            
            key_stats = await self.get_key_stats(fsym_id)
            if 'error' not in key_stats:
                analysis['key_stats'] = key_stats
            
            current_cap = await self.get_current_capitalization(fsym_id)
            if 'error' not in current_cap:
                analysis['current_capitalization'] = current_cap
            
            peers = await self.get_peer_list(fsym_id)
            if 'error' not in peers:
                analysis['peer_list'] = peers
            
            # Generate quantitative metrics from FactSet data
            quantitative_metrics = await self._calculate_quantitative_metrics(analysis)
            analysis['quantitative_metrics'] = quantitative_metrics
            
            # Perform mathematical analysis
            mathematical_analysis = await self._perform_mathematical_analysis(analysis)
            analysis['mathematical_analysis'] = mathematical_analysis
            
            # Generate comprehensive summary using Gemini
            summary_text = self._prepare_summary_text(analysis)
            summary = await self.generate_summary_with_gemini(summary_text, "comprehensive financial analysis")
            analysis['summary'] = summary
            
            self.logger.info(f"Comprehensive analysis completed for {ticker}")
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive analysis: {str(e)}")
            return {'error': str(e)}

    async def _calculate_quantitative_metrics(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate quantitative metrics from FactSet data for quantitative model
        
        Args:
            analysis: Comprehensive analysis data
        
        Returns:
            Dict containing calculated quantitative metrics
        """
        try:
            metrics = {
                'valuation_ratios': {},
                'financial_ratios': {},
                'growth_metrics': {},
                'risk_metrics': {},
                'efficiency_metrics': {}
            }
            
            # Extract data from FactSet responses
            financial_data = analysis.get('financial_highlights', {})
            key_stats_data = analysis.get('key_stats', {})
            current_cap_data = analysis.get('current_capitalization', {})
            
            # Calculate valuation ratios
            if current_cap_data and 'data' in current_cap_data:
                # Extract market cap, enterprise value, etc.
                pass
            
            # Calculate financial ratios
            if financial_data and 'data' in financial_data:
                # Extract revenue, EBITDA, net income, etc.
                pass
            
            # Calculate growth metrics
            # Calculate risk metrics
            # Calculate efficiency metrics
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error calculating quantitative metrics: {str(e)}")
            return {'error': str(e)}

    async def _perform_mathematical_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform mathematical analysis for mathematical model
        
        Args:
            analysis: Comprehensive analysis data
        
        Returns:
            Dict containing mathematical analysis results
        """
        try:
            math_analysis = {
                'statistical_measures': {},
                'trend_analysis': {},
                'correlation_analysis': {},
                'forecasting_models': {},
                'optimization_results': {}
            }
            
            # Perform statistical analysis
            # Analyze trends
            # Calculate correlations
            # Run forecasting models
            # Optimization calculations
            
            return math_analysis
            
        except Exception as e:
            self.logger.error(f"Error performing mathematical analysis: {str(e)}")
            return {'error': str(e)}

    def _prepare_summary_text(self, analysis: Dict[str, Any]) -> str:
        """
        Prepare text for Gemini summary generation
        
        Args:
            analysis: Comprehensive analysis data
        
        Returns:
            Formatted text for summary generation
        """
        try:
            summary_parts = []
            
            # Add overview information
            if analysis.get('overview_report'):
                summary_parts.append("Company Overview:")
                summary_parts.append(str(analysis['overview_report']))
            
            # Add financial highlights
            if analysis.get('financial_highlights'):
                summary_parts.append("Financial Highlights:")
                summary_parts.append(str(analysis['financial_highlights']))
            
            # Add key statistics
            if analysis.get('key_stats'):
                summary_parts.append("Key Statistics:")
                summary_parts.append(str(analysis['key_stats']))
            
            # Add quantitative metrics
            if analysis.get('quantitative_metrics'):
                summary_parts.append("Quantitative Analysis:")
                summary_parts.append(str(analysis['quantitative_metrics']))
            
            # Add mathematical analysis
            if analysis.get('mathematical_analysis'):
                summary_parts.append("Mathematical Analysis:")
                summary_parts.append(str(analysis['mathematical_analysis']))
            
            return "\n\n".join(summary_parts)
            
        except Exception as e:
            self.logger.error(f"Error preparing summary text: {str(e)}")
            return f"Analysis data for {analysis.get('ticker', 'Unknown')}"

    async def extract_themes(self, text: str, include_sentiments: bool = True) -> Dict[str, Any]:
        """
        Extract themes from text using FactSet Natural Language Processing API
        
        Args:
            text: Text to analyze
            include_sentiments: Whether to include sentiment analysis (note: parameter name is 'includeSentiments')
        
        Returns:
            Dict containing theme extraction results
        """
        try:
            endpoint = f"{self.endpoints['nlp']}/themes"
            
            # Use correct parameter name as per YAML spec
            payload = {
                "data": {
                    "text": text,
                    "includeSentiments": include_sentiments  # Correct parameter name
                }
            }
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.post(endpoint, json=payload, headers=headers) as response:
                if response.status == 202:  # Accepted for processing
                    data = await response.json()
                    task_id = data.get('data', {}).get('id')
                    self.logger.info(f"Theme extraction task created with ID: {task_id}")
                    return {'task_id': task_id, 'status': 'processing'}
                else:
                    error_text = await response.text()
                    self.logger.error(f"Theme extraction request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error extracting themes: {str(e)}")
            return {'error': str(e)}

    async def get_theme_results(self, task_id: str) -> Dict[str, Any]:
        """
        Get results from a theme extraction task
        
        Args:
            task_id: Task ID from theme extraction
        
        Returns:
            Dict containing theme extraction results
        """
        try:
            endpoint = f"{self.endpoints['nlp']}/themes/{task_id}"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.get(endpoint, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved theme results for task {task_id}")
                    return data
                elif response.status == 202:
                    return {'status': 'processing', 'message': 'Task still processing'}
                else:
                    error_text = await response.text()
                    self.logger.error(f"Theme results request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting theme results: {str(e)}")
            return {'error': str(e)}

    async def generate_summary(self, text: str, summary_type: str = "summary") -> Dict[str, Any]:
        """
        Generate text summary using FactSet Natural Language Processing API
        
        Args:
            text: Text to summarize
            summary_type: Type of summary (summary, headline, headline-and-summary)
        
        Returns:
            Dict containing summary results
        """
        try:
            endpoint = f"{self.endpoints['nlp']}/summarization/{summary_type}"
            
            # Use correct payload structure as per YAML spec
            payload = {
                "text": text  # Direct text parameter, not nested in data
            }
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.post(endpoint, json=payload, headers=headers) as response:
                if response.status == 201:  # Created
                    data = await response.json()
                    result_id = data.get('result_id')  # Direct result_id, not nested
                    self.logger.info(f"Summary generation task created with ID: {result_id}")
                    return {'result_id': result_id, 'status': 'processing'}
                else:
                    error_text = await response.text()
                    self.logger.error(f"Summary generation request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error generating summary: {str(e)}")
            return {'error': str(e)}

    async def get_summary_results(self, result_id: str) -> Dict[str, Any]:
        """
        Get results from a summary generation task
        
        Args:
            result_id: Result ID from summary generation
        
        Returns:
            Dict containing summary results
        """
        try:
            endpoint = f"{self.endpoints['nlp']}/summarization/results/{result_id}"
            
            headers = await self._get_auth_headers()
            
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.get(endpoint, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Retrieved summary results for {result_id}")
                    return data
                else:
                    error_text = await response.text()
                    self.logger.error(f"Summary results request failed: {response.status} - {error_text}")
                    return {'error': f'Request failed: {response.status}', 'details': error_text}
                    
        except Exception as e:
            self.logger.error(f"Error getting summary results: {str(e)}")
            return {'error': str(e)}

    # COMMENTED OUT - APIs requiring additional permissions
    # async def get_ma_public_targets(self, start_date: Optional[str] = None, end_date: Optional[str] = None, 
    #                               status: str = "PENDING") -> Dict[str, Any]:
    #     """Get M&A public targets deals - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'M&A API requires additional permissions. Please contact FactSet support.'}

    # async def get_ma_company_deals(self, company_ids: List[str], start_date: Optional[str] = None, 
    #                              end_date: Optional[str] = None) -> Dict[str, Any]:
    #     """Get M&A company deals - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'M&A API requires additional permissions. Please contact FactSet support.'}

    # async def get_ma_deal_details(self, deal_ids: List[str]) -> Dict[str, Any]:
    #     """Get M&A deal details - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'M&A API requires additional permissions. Please contact FactSet support.'}

    # async def get_consensus_estimates(self, ids: List[str], metrics: Optional[List[str]] = None, 
    #                             start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
    #     """Get consensus estimates - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'Estimates API requires additional permissions. Please contact FactSet support.'}

    # async def get_fundamentals(self, ids: List[str], metrics: Optional[List[str]] = None, 
    #                      periodicity: str = "ANN") -> Dict[str, Any]:
    #     """Get fundamentals data - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'Fundamentals API requires additional permissions. Please contact FactSet support.'}

    # async def get_tick_history(self, symbol: str, start_date: str, end_date: str, 
    #                      interval: str = "1M") -> Dict[str, Any]:
    #     """Get tick history - COMMENTED OUT - Requires additional permissions"""
    #     return {'error': 'Tick History API requires additional permissions. Please contact FactSet support.'}

    async def _get_auth_headers(self) -> Dict[str, str]:
        """Get authentication headers using official SDK"""
        try:
            access_token = await self._get_access_token()
            return {
                'Authorization': f'Bearer {access_token}',
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            }
        except Exception as e:
            self.logger.error(f"Error getting auth headers: {str(e)}")
            raise

def get_factset_client() -> FactSetClient:
    """Get a FactSet client instance"""
    return FactSetClient()

async def initialize_factset_client():
    """Initialize and test FactSet client"""
    client = FactSetClient()
    result = await client.test_connection()
    return client, result 