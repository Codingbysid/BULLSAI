"""
Portfolio Manager
Manages user portfolio holdings, capital, and trade tracking with fractional shares support
"""

import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from utils.logger import get_logger
from utils.factset_client import FactSetClient
from config import Config

@dataclass
class Trade:
    ticker: str
    action: str  # 'buy', 'sell'
    dollar_amount: float  # Amount in dollars spent/received
    shares: float  # Fractional shares
    price: float
    timestamp: datetime

@dataclass
class Holding:
    ticker: str
    total_shares: float  # Fractional shares
    total_invested: float  # Total dollars invested
    average_price: float  # Average price per share
    last_updated: datetime

class PortfolioManager:
    """Enhanced portfolio manager with factor-based risk management"""
    
    def __init__(self, initial_capital: float = 10000.0):
        self.initial_capital = initial_capital
        self.available_capital = initial_capital
        self.holdings = {}  # ticker -> shares
        self.trade_history = []
        self.logger = get_logger(__name__)
        
        # Initialize FactSet client for risk analytics
        self.factset_client = None
        self._init_factset_client()
        
        self.logger.info(f"Enhanced Portfolio Manager initialized with ${initial_capital:,.2f} capital")

    def _init_factset_client(self):
        """Initialize FactSet client for risk analytics"""
        try:
            config = Config.get_config_dict()
            username = config.get('factset_username')
            api_key = config.get('factset_api_key')
            base_url = config.get('factset_base_url')
            
            if username and username != 'your_factset_username' and api_key and api_key != 'your_factset_api_key':
                self.factset_client = FactSetClient(username, api_key, base_url)
                self.logger.info("FactSet client initialized for risk analytics")
            else:
                self.logger.warning("FactSet API credentials not configured for risk analytics")
                self.factset_client = None
        except Exception as e:
            self.logger.error(f"Failed to initialize FactSet client: {str(e)}")
            self.factset_client = None

    def get_factor_exposures(self) -> Dict[str, float]:
        """
        Get portfolio's risk factor exposures using FactSet Risk Analytics API
        
        Returns:
            Dictionary of factor exposures (e.g., {'Market': 1.05, 'Value': 0.2, 'Momentum': -0.15})
        """
        if not self.factset_client or not self.holdings:
            # Return default exposures if no FactSet client or no holdings
            return {
                'Market': 1.0,
                'Size': 0.0,
                'Value': 0.0,
                'Momentum': 0.0
            }
        
        try:
            # Calculate portfolio weights
            total_value = self.get_total_value()
            if total_value <= 0:
                return {'Market': 1.0, 'Size': 0.0, 'Value': 0.0, 'Momentum': 0.0}
            
            portfolio_weights = {}
            for ticker, shares in self.holdings.items():
                # Get current price (simplified - in real implementation, fetch from market data)
                current_price = 100.0  # Placeholder
                position_value = shares * current_price
                portfolio_weights[ticker] = position_value / total_value
            
            # For now, return estimated factor exposures based on portfolio composition
            # In a full implementation, this would call FactSet Risk Analytics API
            factor_exposures = {
                'Market': 1.0,  # Most portfolios have market exposure
                'Size': 0.0,    # Neutral size exposure
                'Value': 0.0,   # Neutral value exposure  
                'Momentum': 0.0 # Neutral momentum exposure
            }
            
            # Adjust based on portfolio characteristics
            if len(self.holdings) > 10:
                factor_exposures['Size'] = -0.1  # Large cap bias
            elif len(self.holdings) < 5:
                factor_exposures['Size'] = 0.1   # Small cap bias
            
            return factor_exposures
                
        except Exception as e:
            self.logger.error(f"Error calculating factor exposures: {str(e)}")
            return {'Market': 1.0, 'Size': 0.0, 'Value': 0.0, 'Momentum': 0.0}

    def get_risk_profile(self) -> Dict[str, Any]:
        """
        Get comprehensive risk profile including factor exposures and risk metrics
        
        Returns:
            Dictionary containing risk profile information
        """
        factor_exposures = self.get_factor_exposures()
        total_value = self.get_total_value()
        
        # Calculate basic risk metrics
        risk_metrics = {
            'total_value': total_value,
            'available_capital': self.available_capital,
            'invested_capital': total_value - self.available_capital,
            'cash_ratio': self.available_capital / total_value if total_value > 0 else 1.0,
            'position_count': len(self.holdings),
            'largest_position_ratio': self._get_largest_position_ratio(),
            'factor_exposures': factor_exposures
        }
        
        # Calculate risk score based on factor exposures
        risk_score = self._calculate_risk_score(factor_exposures)
        risk_metrics['risk_score'] = risk_score
        
        return risk_metrics

    def _calculate_risk_score(self, factor_exposures: Dict[str, float]) -> float:
        """
        Calculate overall risk score based on factor exposures
        
        Args:
            factor_exposures: Dictionary of factor exposures
            
        Returns:
            Risk score (0-1, where 1 is highest risk)
        """
        risk_score = 0.0
        
        # Market factor exposure (higher = more risk)
        market_exposure = abs(factor_exposures.get('Market', 1.0))
        risk_score += min(market_exposure * 0.3, 0.3)
        
        # Size factor exposure (negative = small cap = more risk)
        size_exposure = factor_exposures.get('Size', 0.0)
        if size_exposure < 0:
            risk_score += abs(size_exposure) * 0.2
        
        # Value factor exposure (negative = growth = potentially more risk)
        value_exposure = factor_exposures.get('Value', 0.0)
        if value_exposure < 0:
            risk_score += abs(value_exposure) * 0.15
        
        # Momentum factor exposure (negative = contrarian = potentially more risk)
        momentum_exposure = factor_exposures.get('Momentum', 0.0)
        if momentum_exposure < 0:
            risk_score += abs(momentum_exposure) * 0.15
        
        # Concentration risk
        largest_position_ratio = self._get_largest_position_ratio()
        risk_score += largest_position_ratio * 0.2
        
        return min(risk_score, 1.0)

    def _get_largest_position_ratio(self) -> float:
        """Get the ratio of the largest position to total portfolio value"""
        if not self.holdings:
            return 0.0
        total_value = self.get_total_value()
        if total_value <= 0:
            return 0.0
        # Use total_invested for each holding to find the largest position
        largest_position_value = max((h.total_invested for h in self.holdings.values()), default=0)
        return largest_position_value / total_value

    def validate_trade(self, ticker: str, action: str, amount: float, price: float) -> Dict[str, Any]:
        """
        Validate a proposed trade against risk management rules
        
        Args:
            ticker: Stock ticker
            action: 'buy' or 'sell'
            amount: Dollar amount or number of shares
            price: Price per share
            
        Returns:
            Validation result dictionary
        """
        validation = {
            'valid': True,
            'reason': 'Trade validated',
            'risk_warnings': []
        }
        
        if action == 'buy':
            # Check available capital
            if amount > self.available_capital:
                validation['valid'] = False
                validation['reason'] = 'Insufficient capital'
                return validation
            
            # Check position concentration limits
            new_position_value = amount
            total_value = self.get_total_value() + new_position_value
            position_ratio = new_position_value / total_value if total_value > 0 else 0
            
            if position_ratio > 0.25:  # Max 25% in single position
                validation['risk_warnings'].append(f"High concentration: {position_ratio:.1%} in {ticker}")
            
            # Check factor exposure limits
            factor_exposures = self.get_factor_exposures()
            for factor, exposure in factor_exposures.items():
                if abs(exposure) > 1.5:  # Max 150% exposure to any factor
                    validation['risk_warnings'].append(f"High {factor} factor exposure: {exposure:.2f}")
        
        elif action == 'sell':
            current_shares = self.holdings.get(ticker, 0)
            if amount > current_shares * price:
                validation['valid'] = False
                validation['reason'] = 'Insufficient shares to sell'
                return validation
        
        return validation

    def set_total_capital(self, total_capital: float):
        """Set your total available capital"""
        self.available_capital = total_capital
        self.logger.info(f"Total capital set to ${total_capital:,.2f}")

    def get_total_capital(self) -> float:
        """Get your total available capital"""
        return self.available_capital

    def record_purchase(self, ticker: str, dollar_amount: float, price_per_share: float):
        """Record a stock purchase with dollar amount and price"""
        ticker = ticker.upper()
        
        # Calculate fractional shares
        shares = dollar_amount / price_per_share
        
        # Validate purchase
        if dollar_amount > self.available_capital:
            raise ValueError(f"Insufficient capital. Need ${dollar_amount:,.2f}, have ${self.available_capital:,.2f}")
        
        # Record the trade
        trade = Trade(
            ticker=ticker,
            action='buy',
            dollar_amount=dollar_amount,
            shares=shares,
            price=price_per_share,
            timestamp=datetime.now()
        )
        self.trade_history.append(trade)
        
        # Update holdings
        if ticker in self.holdings:
            # Add to existing position
            holding = self.holdings[ticker]
            total_shares = holding.total_shares + shares
            total_invested = holding.total_invested + dollar_amount
            average_price = total_invested / total_shares
            
            self.holdings[ticker] = Holding(
                ticker=ticker,
                total_shares=total_shares,
                total_invested=total_invested,
                average_price=average_price,
                last_updated=datetime.now()
            )
        else:
            # New position
            self.holdings[ticker] = Holding(
                ticker=ticker,
                total_shares=shares,
                total_invested=dollar_amount,
                average_price=price_per_share,
                last_updated=datetime.now()
            )
        
        # Update available capital
        self.available_capital -= dollar_amount
        
        self.logger.info(f"Purchase recorded: {ticker} - ${dollar_amount:,.2f} at ${price_per_share:.2f} "
                        f"({shares:.4f} shares). Remaining capital: ${self.available_capital:,.2f}")

    def record_sale(self, ticker: str, shares_to_sell: float, price_per_share: float):
        """Record a stock sale with shares and price"""
        ticker = ticker.upper()
        
        if ticker not in self.holdings:
            raise ValueError(f"No holdings found for {ticker}")
        
        holding = self.holdings[ticker]
        
        if shares_to_sell > holding.total_shares:
            raise ValueError(f"Insufficient shares. Trying to sell {shares_to_sell:.4f}, have {holding.total_shares:.4f}")
        
        # Calculate dollar amount received
        dollar_amount = shares_to_sell * price_per_share
        
        # Record the trade
        trade = Trade(
            ticker=ticker,
            action='sell',
            dollar_amount=dollar_amount,
            shares=shares_to_sell,
            price=price_per_share,
            timestamp=datetime.now()
        )
        self.trade_history.append(trade)
        
        # Update holdings
        remaining_shares = holding.total_shares - shares_to_sell
        
        if remaining_shares <= 0.001:  # Consider it sold out if less than 0.001 shares
            del self.holdings[ticker]
            self.logger.info(f"Position closed: {ticker} - sold all {holding.total_shares:.4f} shares")
        else:
            # Calculate new average price (remains the same for partial sales)
            self.holdings[ticker] = Holding(
                ticker=ticker,
                total_shares=remaining_shares,
                total_invested=holding.total_invested * (remaining_shares / holding.total_shares),
                average_price=holding.average_price,
                last_updated=datetime.now()
            )
            self.logger.info(f"Sale recorded: {ticker} - sold {shares_to_sell:.4f} shares at ${price_per_share:.2f}")
        
        # Update available capital
        self.available_capital += dollar_amount

    def get_holdings_summary(self, current_prices: Optional[Dict[str, float]] = None) -> Dict:
        """Get comprehensive holdings summary"""
        summary = {
            'total_invested': 0.0,
            'current_value': 0.0,
            'total_pnl': 0.0,
            'total_pnl_pct': 0.0,
            'holdings': []
        }
        
        for ticker, holding in self.holdings.items():
            current_price = current_prices.get(ticker, holding.average_price) if current_prices else holding.average_price
            current_value = holding.total_shares * current_price
            pnl = current_value - holding.total_invested
            pnl_pct = (pnl / holding.total_invested * 100) if holding.total_invested > 0 else 0
            
            summary['total_invested'] += holding.total_invested
            summary['current_value'] += current_value
            summary['total_pnl'] += pnl
            
            summary['holdings'].append({
                'ticker': ticker,
                'shares': holding.total_shares,
                'total_invested': holding.total_invested,
                'average_price': holding.average_price,
                'current_price': current_price,
                'current_value': current_value,
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'allocation_pct': (holding.total_invested / summary['total_invested'] * 100) if summary['total_invested'] > 0 else 0
            })
        
        if summary['total_invested'] > 0:
            summary['total_pnl_pct'] = (summary['total_pnl'] / summary['total_invested']) * 100
        
        return summary

    def get_available_capital(self) -> float:
        """Get available capital"""
        return self.available_capital

    def get_holdings(self) -> Dict[str, float]:
        """Get current holdings as ticker -> shares mapping"""
        return {ticker: holding.total_shares for ticker, holding in self.holdings.items()}

    def get_total_portfolio_value(self, current_prices: Optional[Dict[str, float]] = None) -> float:
        """Get total portfolio value including cash"""
        holdings_value = self.get_holdings_summary(current_prices)['current_value']
        return holdings_value + self.available_capital

    def get_position_size_suggestion(self, ticker: str, risk_tolerance: Optional[str] = None) -> Dict:
        """Suggest position size for new investment"""
        if risk_tolerance is None:
            risk_tolerance = 'moderate'
        
        # Risk multipliers based on tolerance
        risk_multipliers = {
            'conservative': 0.05,  # 5% max position
            'moderate': 0.10,      # 10% max position
            'aggressive': 0.15     # 15% max position
        }
        
        max_position_pct = risk_multipliers.get(risk_tolerance, 0.10)
        total_portfolio_value = self.get_total_portfolio_value()
        
        max_investment = total_portfolio_value * max_position_pct
        suggested_investment = min(max_investment, self.available_capital * 0.5)  # Max 50% of available
        
        return {
            'max_investment': max_investment,
            'suggested_investment': suggested_investment,
            'position_pct': (suggested_investment / total_portfolio_value * 100) if total_portfolio_value > 0 else 0
        }

    def get_trade_history(self, ticker: Optional[str] = None) -> List[Dict]:
        """Get trade history, optionally filtered by ticker"""
        trades = self.trade_history
        
        if ticker:
            ticker = ticker.upper()
            trades = [t for t in trades if t.ticker == ticker]
        
        return [
            {
                'ticker': t.ticker,
                'action': t.action,
                'dollar_amount': t.dollar_amount,
                'shares': t.shares,
                'price': t.price,
                'timestamp': t.timestamp.isoformat()
            }
            for t in trades
        ]

    def get_total_value(self) -> float:
        """Get total portfolio value including cash"""
        holdings_value = sum(holding.total_invested for holding in self.holdings.values())
        return self.available_capital + holdings_value

    def validate_purchase(self, ticker: str, dollar_amount: float) -> Dict:
        """Validate if a purchase is possible"""
        result = {
            'valid': False,
            'reason': '',
            'suggested_max': 0.0
        }
        
        if dollar_amount > self.available_capital:
            result['reason'] = f"Insufficient capital. Need ${dollar_amount:,.2f}, have ${self.available_capital:,.2f}"
            result['suggested_max'] = self.available_capital
        else:
            result['valid'] = True
        
        return result

    def get_portfolio_allocation(self, current_prices: Optional[Dict[str, float]] = None) -> Dict[str, float]:
        """Get portfolio allocation percentages"""
        summary = self.get_holdings_summary(current_prices)
        total_value = summary['current_value']
        
        if total_value == 0:
            return {}
        
        allocation = {}
        for holding in summary['holdings']:
            allocation[holding['ticker']] = holding['allocation_pct']
        
        return allocation

    def get_risk_tolerance(self) -> str:
        """Get current risk tolerance setting"""
        return getattr(self, '_risk_tolerance', 'moderate')

    def set_risk_tolerance(self, risk_tolerance: str):
        """Set risk tolerance level"""
        valid_levels = ['conservative', 'moderate', 'aggressive']
        if risk_tolerance.lower() in valid_levels:
            self._risk_tolerance = risk_tolerance.lower()
            self.logger.info(f"Risk tolerance set to: {self._risk_tolerance}")
        else:
            self.logger.warning(f"Invalid risk tolerance: {risk_tolerance}. Using 'moderate'")
            self._risk_tolerance = 'moderate'

    def get_state(self) -> Dict:
        """Get current portfolio state for persistence"""
        return {
            'total_capital': self.get_total_capital(),
            'available_capital': self.available_capital,
            'risk_tolerance': self.get_risk_tolerance(),
            'holdings': {
                ticker: {
                    'shares': holding.total_shares,
                    'avg_price': holding.average_price,
                    'total_invested': holding.total_invested
                }
                for ticker, holding in self.holdings.items()
            },
            'trade_history': [
                {
                    'ticker': trade.ticker,
                    'action': trade.action,
                    'dollar_amount': trade.dollar_amount,
                    'shares': trade.shares,
                    'price': trade.price,
                    'timestamp': trade.timestamp.isoformat()
                }
                for trade in self.trade_history
            ]
        }
    
    async def get_portfolio(self) -> Dict:
        """Get current portfolio data for analysis"""
        try:
            current_prices = {}  # In production, fetch real prices
            
            # Calculate portfolio summary
            holdings_summary = self.get_holdings_summary(current_prices)
            total_value = self.get_total_portfolio_value(current_prices)
            
            # Get positions
            positions = []
            for ticker, holding in self.holdings.items():
                position = {
                    'ticker': ticker,
                    'shares': holding.total_shares,
                    'avg_price': holding.average_price,
                    'total_invested': holding.total_invested,
                    'current_price': current_prices.get(ticker, 100.0),  # Default price
                    'market_value': holding.total_shares * current_prices.get(ticker, 100.0),
                    'unrealized_pnl': (holding.total_shares * current_prices.get(ticker, 100.0)) - holding.total_invested,
                    'allocation_pct': ((holding.total_shares * current_prices.get(ticker, 100.0)) / total_value * 100) if total_value > 0 else 0
                }
                positions.append(position)
            
            portfolio_data = {
                'total_value': total_value,
                'cash': self.available_capital,
                'invested_capital': total_value - self.available_capital,
                'positions': positions,
                'position_count': len(positions),
                'risk_tolerance': self.get_risk_tolerance(),
                'risk_metrics': self.get_risk_profile(),
                'as_of_date': datetime.now().isoformat()
            }
            
            return portfolio_data
            
        except Exception as e:
            self.logger.error(f"Error getting portfolio data: {str(e)}")
            return {
                'total_value': self.initial_capital,
                'cash': self.available_capital,
                'invested_capital': 0,
                'positions': [],
                'error': str(e)
            }

    def load_personal_portfolio(self) -> bool:
        """Load personal portfolio data from JSON file"""
        try:
            import json
            import os
            
            portfolio_file = 'data/personal_portfolio.json'
            
            if not os.path.exists(portfolio_file):
                self.logger.info("No personal portfolio file found. Using default portfolio.")
                return False
            
            with open(portfolio_file, 'r') as f:
                portfolio_data = json.load(f)
            
            # Load free cash
            self.available_capital = portfolio_data.get('free_cash', 0.0)
            
            # Load positions
            positions = portfolio_data.get('positions', [])
            
            for position in positions:
                ticker = position['ticker']
                total_invested = position['total_invested']
                shares = position['shares']
                avg_cost = position['average_cost']
                
                # Create holding
                holding = Holding(
                    ticker=ticker,
                    total_shares=shares,
                    total_invested=total_invested,
                    average_price=avg_cost,
                    last_updated=datetime.now()
                )
                
                self.holdings[ticker] = holding
                
                # Record the purchase in trade history
                trade = Trade(
                    ticker=ticker,
                    action='buy',
                    dollar_amount=total_invested,
                    shares=shares,
                    price=avg_cost,
                    timestamp=datetime.now()
                )
                self.trade_history.append(trade)
            
            summary = portfolio_data.get('summary', {})
            self.logger.info(f"Personal portfolio loaded successfully:")
            self.logger.info(f"  Free Cash: ${self.available_capital:.2f}")
            self.logger.info(f"  Total Invested: ${summary.get('total_invested', 0):.2f}")
            self.logger.info(f"  Total Profit/Loss: ${summary.get('total_profit', 0):.2f}")
            self.logger.info(f"  Positions: {len(positions)}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading personal portfolio: {str(e)}")
            return False

    async def initialize(self):
        """Initialize portfolio manager with personal data"""
        try:
            # Try to load personal portfolio first
            personal_loaded = self.load_personal_portfolio()
            
            if personal_loaded:
                self.logger.info("Personal portfolio loaded successfully")
            else:
                self.logger.info("Using default portfolio configuration")
            
            # Initialize FactSet client if available
            if self.factset_client:
                self.logger.info("FactSet client available for risk analytics")
            
            self.logger.info("Portfolio manager initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Portfolio manager initialization failed: {str(e)}")
            raise
