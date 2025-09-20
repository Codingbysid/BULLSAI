#!/usr/bin/env python3
"""
Backtesting Validation Framework
Comprehensive backtesting and performance validation of trading strategies
"""

import os
import sys
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Python_RL'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import get_logger

class BacktestValidator:
    """Comprehensive backtesting validation framework"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.backtest_results = {}
        self.performance_metrics = {}
        
        # Backtesting parameters
        self.initial_capital = 100000  # $100,000 starting capital
        self.commission_rate = 0.001   # 0.1% commission
        self.slippage = 0.0005         # 0.05% slippage
        
        # Performance thresholds
        self.min_sharpe_ratio = 1.0
        self.max_drawdown_threshold = 0.20  # 20% max drawdown
        self.min_total_return = 0.10        # 10% minimum return
        
        self.logger.info("Backtest Validator initialized")
    
    def load_historical_data(self) -> Dict[str, pd.DataFrame]:
        """Load historical data for backtesting"""
        try:
            self.logger.info("Loading historical data for backtesting...")
            
            dataset_path = os.path.join(os.path.dirname(__file__), '..', 'Datasets')
            data = {}
            
            # Load CSV files
            csv_files = [f for f in os.listdir(dataset_path) if f.endswith('.csv')]
            
            for csv_file in csv_files:
                ticker = csv_file.replace('.csv', '').upper()
                file_path = os.path.join(dataset_path, csv_file)
                
                try:
                    df = pd.read_csv(file_path)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df = df.sort_values('Date').reset_index(drop=True)
                    data[ticker] = df
                    self.logger.info(f"Loaded {ticker}: {len(df)} rows from {df['Date'].min()} to {df['Date'].max()}")
                except Exception as e:
                    self.logger.error(f"Error loading {csv_file}: {str(e)}")
            
            return data
            
        except Exception as e:
            self.logger.error(f"Error loading historical data: {str(e)}")
            return {}
    
    def calculate_technical_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical analysis signals"""
        try:
            # Copy dataframe to avoid modifying original
            signals = df.copy()
            
            # Moving averages
            signals['SMA_20'] = signals['Close'].rolling(window=20).mean()
            signals['SMA_50'] = signals['Close'].rolling(window=50).mean()
            
            # RSI
            delta = signals['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            signals['RSI'] = 100 - (100 / (1 + rs))
            
            # MACD
            signals['EMA_12'] = signals['Close'].ewm(span=12).mean()
            signals['EMA_26'] = signals['Close'].ewm(span=26).mean()
            signals['MACD'] = signals['EMA_12'] - signals['EMA_26']
            signals['MACD_Signal'] = signals['MACD'].ewm(span=9).mean()
            
            # Bollinger Bands
            signals['BB_Middle'] = signals['Close'].rolling(window=20).mean()
            bb_std = signals['Close'].rolling(window=20).std()
            signals['BB_Upper'] = signals['BB_Middle'] + (bb_std * 2)
            signals['BB_Lower'] = signals['BB_Middle'] - (bb_std * 2)
            
            # Generate trading signals
            signals['Signal'] = 0  # 0: Hold, 1: Buy, -1: Sell
            
            # Buy signals
            buy_conditions = (
                (signals['Close'] > signals['SMA_20']) &
                (signals['RSI'] < 70) &
                (signals['MACD'] > signals['MACD_Signal']) &
                (signals['Close'] > signals['BB_Lower'])
            )
            signals.loc[buy_conditions, 'Signal'] = 1
            
            # Sell signals
            sell_conditions = (
                (signals['Close'] < signals['SMA_20']) &
                (signals['RSI'] > 30) &
                (signals['MACD'] < signals['MACD_Signal']) &
                (signals['Close'] < signals['BB_Upper'])
            )
            signals.loc[sell_conditions, 'Signal'] = -1
            
            return signals
            
        except Exception as e:
            self.logger.error(f"Error calculating technical signals: {str(e)}")
            return df
    
    def run_backtest(self, df: pd.DataFrame, ticker: str) -> Dict[str, Any]:
        """Run backtest on historical data"""
        try:
            self.logger.info(f"Running backtest for {ticker}...")
            
            # Calculate signals
            signals = self.calculate_technical_signals(df)
            
            # Initialize backtest variables
            capital = self.initial_capital
            shares = 0
            trades = []
            portfolio_values = []
            
            for i in range(1, len(signals)):
                current_price = signals.iloc[i]['Close']
                signal = signals.iloc[i]['Signal']
                date = signals.iloc[i]['Date']
                
                # Execute trades based on signals
                if signal == 1 and shares == 0:  # Buy signal
                    # Calculate shares to buy
                    available_capital = capital * 0.95  # Use 95% of capital
                    shares = int(available_capital / current_price)
                    cost = shares * current_price * (1 + self.commission_rate + self.slippage)
                    capital -= cost
                    
                    trades.append({
                        'date': date,
                        'action': 'BUY',
                        'shares': shares,
                        'price': current_price,
                        'cost': cost,
                        'capital': capital
                    })
                
                elif signal == -1 and shares > 0:  # Sell signal
                    # Sell all shares
                    proceeds = shares * current_price * (1 - self.commission_rate - self.slippage)
                    capital += proceeds
                    
                    trades.append({
                        'date': date,
                        'action': 'SELL',
                        'shares': shares,
                        'price': current_price,
                        'proceeds': proceeds,
                        'capital': capital
                    })
                    
                    shares = 0
                
                # Calculate current portfolio value
                portfolio_value = capital + (shares * current_price)
                portfolio_values.append({
                    'date': date,
                    'portfolio_value': portfolio_value,
                    'capital': capital,
                    'shares': shares,
                    'price': current_price
                })
            
            # Calculate performance metrics
            performance = self._calculate_performance_metrics(portfolio_values, trades)
            
            return {
                'ticker': ticker,
                'initial_capital': self.initial_capital,
                'final_value': portfolio_values[-1]['portfolio_value'] if portfolio_values else self.initial_capital,
                'total_return': performance['total_return'],
                'annualized_return': performance['annualized_return'],
                'sharpe_ratio': performance['sharpe_ratio'],
                'max_drawdown': performance['max_drawdown'],
                'volatility': performance['volatility'],
                'trade_count': len(trades),
                'win_rate': performance['win_rate'],
                'trades': trades,
                'portfolio_values': portfolio_values
            }
            
        except Exception as e:
            self.logger.error(f"Error running backtest for {ticker}: {str(e)}")
            return {'error': str(e)}
    
    def _calculate_performance_metrics(self, portfolio_values: List[Dict], trades: List[Dict]) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        try:
            if not portfolio_values:
                return {
                    'total_return': 0.0,
                    'annualized_return': 0.0,
                    'sharpe_ratio': 0.0,
                    'max_drawdown': 0.0,
                    'volatility': 0.0,
                    'win_rate': 0.0
                }
            
            # Convert to DataFrame for easier calculations
            df = pd.DataFrame(portfolio_values)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Calculate returns
            df['daily_return'] = df['portfolio_value'].pct_change()
            
            # Total return
            initial_value = df['portfolio_value'].iloc[0]
            final_value = df['portfolio_value'].iloc[-1]
            total_return = (final_value - initial_value) / initial_value
            
            # Annualized return
            days = (df['date'].iloc[-1] - df['date'].iloc[0]).days
            years = days / 365.25
            annualized_return = ((final_value / initial_value) ** (1 / years)) - 1 if years > 0 else 0
            
            # Volatility
            volatility = df['daily_return'].std() * np.sqrt(252)  # Annualized
            
            # Sharpe ratio
            risk_free_rate = 0.02  # 2% risk-free rate
            sharpe_ratio = (annualized_return - risk_free_rate) / volatility if volatility > 0 else 0
            
            # Maximum drawdown
            df['cumulative_max'] = df['portfolio_value'].cummax()
            df['drawdown'] = (df['portfolio_value'] - df['cumulative_max']) / df['cumulative_max']
            max_drawdown = df['drawdown'].min()
            
            # Win rate (for trades)
            if trades:
                profitable_trades = 0
                for i in range(0, len(trades), 2):  # Buy-sell pairs
                    if i + 1 < len(trades):
                        buy_trade = trades[i]
                        sell_trade = trades[i + 1]
                        if sell_trade['proceeds'] > buy_trade['cost']:
                            profitable_trades += 1
                
                win_rate = profitable_trades / (len(trades) // 2) if len(trades) > 1 else 0
            else:
                win_rate = 0.0
            
            return {
                'total_return': total_return,
                'annualized_return': annualized_return,
                'sharpe_ratio': sharpe_ratio,
                'max_drawdown': abs(max_drawdown),
                'volatility': volatility,
                'win_rate': win_rate
            }
            
        except Exception as e:
            self.logger.error(f"Error calculating performance metrics: {str(e)}")
            return {
                'total_return': 0.0,
                'annualized_return': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'volatility': 0.0,
                'win_rate': 0.0
            }
    
    def validate_strategy_performance(self, backtest_results: Dict[str, Any]) -> Dict[str, Any]:
        """Validate strategy performance against thresholds"""
        try:
            validation_results = {}
            
            for ticker, result in backtest_results.items():
                if 'error' in result:
                    validation_results[ticker] = {'status': 'error', 'message': result['error']}
                    continue
                
                # Check performance thresholds
                performance = {
                    'sharpe_ratio_pass': result['sharpe_ratio'] >= self.min_sharpe_ratio,
                    'drawdown_pass': result['max_drawdown'] <= self.max_drawdown_threshold,
                    'return_pass': result['total_return'] >= self.min_total_return,
                    'trade_count_sufficient': result['trade_count'] >= 10
                }
                
                # Overall validation
                all_passed = all(performance.values())
                
                validation_results[ticker] = {
                    'status': 'passed' if all_passed else 'failed',
                    'performance_checks': performance,
                    'metrics': {
                        'sharpe_ratio': result['sharpe_ratio'],
                        'max_drawdown': result['max_drawdown'],
                        'total_return': result['total_return'],
                        'trade_count': result['trade_count']
                    },
                    'recommendations': self._generate_recommendations(result, performance)
                }
            
            return validation_results
            
        except Exception as e:
            self.logger.error(f"Error validating strategy performance: {str(e)}")
            return {'error': str(e)}
    
    def _generate_recommendations(self, result: Dict[str, Any], performance: Dict[str, bool]) -> List[str]:
        """Generate recommendations based on performance"""
        recommendations = []
        
        if not performance['sharpe_ratio_pass']:
            recommendations.append("Sharpe ratio below threshold. Consider risk management improvements.")
        
        if not performance['drawdown_pass']:
            recommendations.append("Maximum drawdown too high. Implement stop-loss mechanisms.")
        
        if not performance['return_pass']:
            recommendations.append("Total return below target. Review signal generation logic.")
        
        if not performance['trade_count_sufficient']:
            recommendations.append("Insufficient trades for reliable performance assessment.")
        
        if result['win_rate'] < 0.5:
            recommendations.append("Win rate below 50%. Review entry/exit criteria.")
        
        return recommendations
    
    def run_comprehensive_backtest(self) -> Dict[str, Any]:
        """Run comprehensive backtesting validation"""
        try:
            self.logger.info("Starting comprehensive backtesting validation...")
            
            # Load historical data
            historical_data = self.load_historical_data()
            
            if not historical_data:
                return {'error': 'No historical data available for backtesting'}
            
            # Run backtests for each ticker
            backtest_results = {}
            for ticker, df in historical_data.items():
                result = self.run_backtest(df, ticker)
                backtest_results[ticker] = result
            
            # Validate performance
            validation_results = self.validate_strategy_performance(backtest_results)
            
            # Generate summary
            summary = self._generate_backtest_summary(backtest_results, validation_results)
            
            # Save results
            self._save_backtest_results({
                'backtest_results': backtest_results,
                'validation_results': validation_results,
                'summary': summary,
                'timestamp': datetime.now().isoformat()
            })
            
            # Print summary
            self._print_backtest_summary(summary)
            
            return {
                'backtest_results': backtest_results,
                'validation_results': validation_results,
                'summary': summary
            }
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive backtest: {str(e)}")
            return {'error': str(e)}
    
    def _generate_backtest_summary(self, backtest_results: Dict[str, Any], validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate backtesting summary"""
        try:
            total_tickers = len(backtest_results)
            passed_tickers = sum(1 for result in validation_results.values() if result.get('status') == 'passed')
            failed_tickers = total_tickers - passed_tickers
            
            # Calculate average metrics
            metrics = []
            for result in backtest_results.values():
                if 'error' not in result:
                    metrics.append({
                        'total_return': result['total_return'],
                        'sharpe_ratio': result['sharpe_ratio'],
                        'max_drawdown': result['max_drawdown'],
                        'trade_count': result['trade_count']
                    })
            
            if metrics:
                avg_metrics = {
                    'avg_total_return': np.mean([m['total_return'] for m in metrics]),
                    'avg_sharpe_ratio': np.mean([m['sharpe_ratio'] for m in metrics]),
                    'avg_max_drawdown': np.mean([m['max_drawdown'] for m in metrics]),
                    'avg_trade_count': np.mean([m['trade_count'] for m in metrics])
                }
            else:
                avg_metrics = {
                    'avg_total_return': 0.0,
                    'avg_sharpe_ratio': 0.0,
                    'avg_max_drawdown': 0.0,
                    'avg_trade_count': 0.0
                }
            
            return {
                'total_tickers': total_tickers,
                'passed_tickers': passed_tickers,
                'failed_tickers': failed_tickers,
                'pass_rate': passed_tickers / total_tickers if total_tickers > 0 else 0,
                'average_metrics': avg_metrics,
                'validation_thresholds': {
                    'min_sharpe_ratio': self.min_sharpe_ratio,
                    'max_drawdown_threshold': self.max_drawdown_threshold,
                    'min_total_return': self.min_total_return
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error generating backtest summary: {str(e)}")
            return {'error': str(e)}
    
    def _save_backtest_results(self, results: Dict[str, Any]):
        """Save backtesting results to file"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"backtest_results_{timestamp}.json"
            filepath = os.path.join(os.path.dirname(__file__), filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Backtest results saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving backtest results: {str(e)}")
    
    def _print_backtest_summary(self, summary: Dict[str, Any]):
        """Print backtesting summary"""
        if 'error' in summary:
            print(f"❌ Backtesting failed: {summary['error']}")
            return
        
        print("\n" + "="*60)
        print("📈 BACKTESTING VALIDATION RESULTS")
        print("="*60)
        print(f"📊 Total Tickers Tested: {summary['total_tickers']}")
        print(f"✅ Tickers Passing Validation: {summary['passed_tickers']}")
        print(f"❌ Tickers Failing Validation: {summary['failed_tickers']}")
        print(f"📈 Pass Rate: {summary['pass_rate']:.1%}")
        
        avg_metrics = summary['average_metrics']
        print(f"\n📊 Average Performance Metrics:")
        print(f"   • Total Return: {avg_metrics['avg_total_return']:.2%}")
        print(f"   • Sharpe Ratio: {avg_metrics['avg_sharpe_ratio']:.2f}")
        print(f"   • Max Drawdown: {avg_metrics['avg_max_drawdown']:.2%}")
        print(f"   • Trade Count: {avg_metrics['avg_trade_count']:.0f}")
        
        print("="*60)

def main():
    """Main backtesting function"""
    validator = BacktestValidator()
    results = validator.run_comprehensive_backtest()
    
    if 'error' not in results:
        print("✅ Backtesting validation completed successfully!")
    else:
        print(f"❌ Backtesting validation failed: {results['error']}")

if __name__ == "__main__":
    main() 