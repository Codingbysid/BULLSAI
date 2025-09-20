#!/usr/bin/env python3
"""
Main Investment Bot Application
AI-powered trading assistant with restricted ticker analysis
"""

import asyncio
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

import sys
import os

# Add parent directory to path for utils imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from enhanced_trading_assistant import EnhancedTradingAssistant
from profile_manager import ProfileManager
from portfolio_manager import PortfolioManager
from utils.logger import get_logger

# Restricted tickers for rate limit compliance
ALLOWED_TICKERS = ['MSFT', 'AAPL', 'TSLA', 'VOO']

class InvestmentBotApp:
    """Main investment bot application with restricted ticker analysis"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.trading_assistant = EnhancedTradingAssistant()
        self.profile_manager = ProfileManager()
        self.portfolio_manager = PortfolioManager()
        
        # Application state
        self.current_profile = None
        self.conversation_history = []
        
        self.logger.info("Investment Bot Application initialized")

    async def start(self):
        """Start the investment bot application"""
        print("🚀 AI Investment Bot - Restricted Analysis Mode")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Allowed tickers: {', '.join(ALLOWED_TICKERS)}")
        print("=" * 60)
        
        try:
            # Initialize profile management
            await self._setup_profile()
            
            # Main application loop
            await self._main_menu()
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Thanks for using the Investment Bot.")
        except Exception as e:
            self.logger.error(f"Application error: {str(e)}")
            print(f"\n❌ Application error: {str(e)}")
        finally:
            await self._cleanup()

    async def _setup_profile(self):
        """Setup user profile"""
        print("\n📋 Profile Setup")
        print("-" * 30)
        
        profiles = self.profile_manager.list_profiles()
        
        if profiles:
            print("Available profiles:")
            for i, profile in enumerate(profiles, 1):
                print(f"{i}. {profile['name']}: {profile['description']}")
            print(f"{len(profiles) + 1}. Create new profile")
            
            try:
                choice = int(input(f"\nSelect option (1-{len(profiles) + 1}): "))
                
                if 1 <= choice <= len(profiles):
                    # Load existing profile
                    selected_profile = profiles[choice - 1]
                    success = self.profile_manager.load_profile(selected_profile['name'])
                    if success:
                        self.current_profile = selected_profile['name']
                        print(f"✅ Loaded profile: {selected_profile['name']}")
                    else:
                        print("❌ Failed to load profile")
                        await self._create_new_profile()
                elif choice == len(profiles) + 1:
                    # Create new profile
                    await self._create_new_profile()
                else:
                    print("Invalid selection")
                    await self._create_new_profile()
                    
            except ValueError:
                print("Invalid input")
                await self._create_new_profile()
        else:
            print("No profiles found. Creating new profile...")
            await self._create_new_profile()

    async def _create_new_profile(self):
        """Create a new profile"""
        print("\n🆕 Creating New Profile")
        print("-" * 25)
        
        name = input("Enter profile name: ").strip()
        if not name:
            name = f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        description = input("Enter profile description (optional): ").strip()
        if not description:
            description = "Default investment profile"
        
        # Create default portfolio
        portfolio_data = {
            'free_cash': 10000.0,
            'positions': [],
            'summary': {
                'total_invested': 0.0,
                'total_profit': 0.0,
                'total_portfolio_value': 10000.0,
                'setup_date': datetime.now().isoformat(),
                'position_count': 0
            }
        }
        
        success = self.profile_manager.create_profile(name, description, portfolio_data)
        if success:
            self.current_profile = name
            print(f"✅ Created profile: {name}")
        else:
            print("❌ Failed to create profile")

    async def _main_menu(self):
        """Main application menu"""
        while True:
            print("\n" + "=" * 60)
            print("🎯 MAIN MENU")
            print("=" * 60)
            print(f"Current Profile: {self.current_profile or 'None'}")
            print()
            print("1. 📊 View Portfolio")
            print("2. 📈 Get Trading Recommendations")
            print("3. 🔍 Analyze Specific Ticker")
            print("4. 📋 Profile Management")
            print("5. 📚 View Analysis History")
            print("6. 🎓 Record Trade Results (RL Training)")
            print("7. ⚙️  Settings")
            print("8. ❌ Exit")
            print("-" * 60)
            
            try:
                choice = int(input("Select option (1-8): "))
                
                if choice == 1:
                    await self._view_portfolio()
                elif choice == 2:
                    await self._get_trading_recommendations()
                elif choice == 3:
                    await self._analyze_specific_ticker()
                elif choice == 4:
                    await self._profile_management()
                elif choice == 5:
                    await self._view_analysis_history()
                elif choice == 6:
                    await self._record_trade_results()
                elif choice == 7:
                    await self._settings()
                elif choice == 8:
                    print("\n👋 Exiting application...")
                    break
                else:
                    print("❌ Invalid selection. Please try again.")
                    
            except ValueError:
                print("❌ Invalid input. Please enter a number.")
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break

    async def _view_portfolio(self):
        """View current portfolio"""
        print("\n📊 PORTFOLIO OVERVIEW")
        print("-" * 40)
        
        try:
            portfolio_data = self.portfolio_manager.get_portfolio_data()
            
            if portfolio_data:
                summary = portfolio_data.get('summary', {})
                positions = portfolio_data.get('positions', [])
                
                print(f"Total Portfolio Value: ${summary.get('total_portfolio_value', 0):,.2f}")
                print(f"Free Cash: ${portfolio_data.get('free_cash', 0):,.2f}")
                print(f"Total Invested: ${summary.get('total_invested', 0):,.2f}")
                print(f"Total Profit/Loss: ${summary.get('total_profit', 0):,.2f}")
                print(f"Number of Positions: {summary.get('position_count', 0)}")
                
                if positions:
                    print("\n📈 Current Positions:")
                    print("-" * 30)
                    for pos in positions:
                        ticker = pos.get('ticker', 'Unknown')
                        shares = pos.get('shares', 0)
                        avg_cost = pos.get('average_cost', 0)
                        total_invested = pos.get('total_invested', 0)
                        current_profit = pos.get('current_profit', 0)
                        
                        print(f"{ticker}:")
                        print(f"  Shares: {shares:.2f}")
                        print(f"  Avg Cost: ${avg_cost:.2f}")
                        print(f"  Total Invested: ${total_invested:.2f}")
                        print(f"  P&L: ${current_profit:.2f}")
                        print()
            else:
                print("❌ No portfolio data available")
                
        except Exception as e:
            self.logger.error(f"Error viewing portfolio: {str(e)}")
            print(f"❌ Error viewing portfolio: {str(e)}")

    async def _get_trading_recommendations(self):
        """Get trading recommendations for all allowed tickers"""
        print("\n📈 TRADING RECOMMENDATIONS")
        print("-" * 40)
        print(f"Analyzing allowed tickers: {', '.join(ALLOWED_TICKERS)}")
        print()
        
        recommendations = []
        
        for ticker in ALLOWED_TICKERS:
            try:
                print(f"🔍 Analyzing {ticker}...")
                
                analysis = await self.trading_assistant.get_trading_analysis(
                    ticker, 
                    user_id=self.current_profile,
                    analysis_type="comprehensive"
                )
                
                if analysis and 'error' not in analysis:
                    suggestions = analysis.get('trading_suggestions', {})
                    primary_action = suggestions.get('primary_action', 'monitor')
                    confidence_level = suggestions.get('confidence_level', 'unknown')
                    confidence_score = analysis.get('confidence_score', 0)
                    
                    recommendation = {
                        'ticker': ticker,
                        'action': primary_action,
                        'confidence_level': confidence_level,
                        'confidence_score': confidence_score,
                        'analysis': analysis
                    }
                    
                    recommendations.append(recommendation)
                    
                    print(f"✅ {ticker}: {primary_action.upper()} (Confidence: {confidence_level})")
                else:
                    print(f"❌ {ticker}: Analysis failed")
                    
            except Exception as e:
                self.logger.error(f"Error analyzing {ticker}: {str(e)}")
                print(f"❌ {ticker}: Error during analysis")
        
        # Display summary
        if recommendations:
            print("\n📋 RECOMMENDATION SUMMARY")
            print("-" * 40)
            
            buy_signals = [r for r in recommendations if r['action'] == 'buy']
            sell_signals = [r for r in recommendations if r['action'] == 'sell']
            hold_signals = [r for r in recommendations if r['action'] == 'hold']
            monitor_signals = [r for r in recommendations if r['action'] == 'monitor']
            
            print(f"🟢 BUY signals: {len(buy_signals)}")
            for rec in buy_signals:
                print(f"  • {rec['ticker']} (Confidence: {rec['confidence_level']})")
            
            print(f"\n🔴 SELL signals: {len(sell_signals)}")
            for rec in sell_signals:
                print(f"  • {rec['ticker']} (Confidence: {rec['confidence_level']})")
            
            print(f"\n🟡 HOLD signals: {len(hold_signals)}")
            for rec in hold_signals:
                print(f"  • {rec['ticker']} (Confidence: {rec['confidence_level']})")
            
            print(f"\n🔵 MONITOR signals: {len(monitor_signals)}")
            for rec in monitor_signals:
                print(f"  • {rec['ticker']} (Confidence: {rec['confidence_level']})")
        
        # Store recommendations in conversation history
        self.conversation_history.append({
            'timestamp': datetime.now().isoformat(),
            'type': 'recommendations',
            'data': recommendations
        })

    async def _analyze_specific_ticker(self):
        """Analyze a specific ticker"""
        print("\n🔍 SPECIFIC TICKER ANALYSIS")
        print("-" * 40)
        print(f"Allowed tickers: {', '.join(ALLOWED_TICKERS)}")
        print()
        
        ticker = input("Enter ticker symbol: ").strip().upper()
        
        if ticker not in ALLOWED_TICKERS:
            print(f"❌ {ticker} is not in the allowed ticker list.")
            print(f"Please choose from: {', '.join(ALLOWED_TICKERS)}")
            return
        
        try:
            print(f"\n🔍 Analyzing {ticker}...")
            
            analysis = await self.trading_assistant.get_trading_analysis(
                ticker,
                user_id=self.current_profile,
                analysis_type="comprehensive"
            )
            
            if analysis and 'error' not in analysis:
                await self._display_detailed_analysis(ticker, analysis)
                
                # Store in conversation history
                self.conversation_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'type': 'specific_analysis',
                    'ticker': ticker,
                    'data': analysis
                })
            else:
                print(f"❌ Analysis failed for {ticker}")
                
        except Exception as e:
            self.logger.error(f"Error analyzing {ticker}: {str(e)}")
            print(f"❌ Error analyzing {ticker}: {str(e)}")

    async def _display_detailed_analysis(self, ticker: str, analysis: Dict):
        """Display detailed analysis results"""
        print(f"\n📊 DETAILED ANALYSIS: {ticker}")
        print("=" * 50)
        
        # Market Overview
        market_overview = analysis.get('market_overview', {})
        print("\n📈 MARKET OVERVIEW")
        print("-" * 20)
        current_price = market_overview.get('current_price', 'N/A')
        price_change = market_overview.get('price_change', 'N/A')
        print(f"Current Price: ${current_price}")
        print(f"Price Change: {price_change}")
        
        # Technical Analysis
        technical = analysis.get('technical_analysis', {})
        print("\n🔧 TECHNICAL ANALYSIS")
        print("-" * 20)
        rsi = technical.get('rsi', 'N/A')
        macd_signal = technical.get('macd_signal', 'N/A')
        trend = technical.get('trend', 'N/A')
        print(f"RSI: {rsi}")
        print(f"MACD Signal: {macd_signal}")
        print(f"Trend: {trend}")
        
        # Trading Suggestions
        suggestions = analysis.get('trading_suggestions', {})
        print("\n💡 TRADING SUGGESTIONS")
        print("-" * 20)
        primary_action = suggestions.get('primary_action', 'N/A')
        confidence_level = suggestions.get('confidence_level', 'N/A')
        rationale = suggestions.get('rationale', [])
        print(f"Primary Action: {primary_action.upper()}")
        print(f"Confidence Level: {confidence_level}")
        if rationale:
            print("Rationale:")
            for reason in rationale[:3]:  # Show first 3 reasons
                print(f"  • {reason}")
        
        # Risk Assessment
        risk_assessment = analysis.get('risk_assessment', {})
        print("\n⚠️ RISK ASSESSMENT")
        print("-" * 20)
        risk_level = risk_assessment.get('overall_risk_level', 'N/A')
        risk_score = risk_assessment.get('risk_score', 'N/A')
        print(f"Risk Level: {risk_level}")
        print(f"Risk Score: {risk_score}")
        
        # Confidence Score
        confidence_score = analysis.get('confidence_score', 0)
        print(f"\n🎯 Overall Confidence: {confidence_score:.2f}")

    async def _profile_management(self):
        """Profile management submenu"""
        while True:
            print("\n📋 PROFILE MANAGEMENT")
            print("-" * 30)
            print("1. 🔄 Switch Profile")
            print("2. 💾 Save Current Profile")
            print("3. 🗑️ Delete Profile")
            print("4. 📊 Create New Profile")
            print("5. 🔙 Back to Main Menu")
            print("-" * 30)
            
            try:
                choice = int(input("Select option (1-5): "))
                
                if choice == 1:
                    await self._switch_profile()
                elif choice == 2:
                    await self._save_current_profile()
                elif choice == 3:
                    await self._delete_profile()
                elif choice == 4:
                    await self._create_new_profile()
                elif choice == 5:
                    break
                else:
                    print("❌ Invalid selection")
                    
            except ValueError:
                print("❌ Invalid input")
            except KeyboardInterrupt:
                break

    async def _switch_profile(self):
        """Switch to a different profile"""
        profiles = self.profile_manager.list_profiles()
        
        if not profiles:
            print("❌ No profiles available")
            return
        
        print("\n🔄 Available Profiles:")
        for i, profile in enumerate(profiles, 1):
            print(f"{i}. {profile['name']}: {profile['description']}")
        
        try:
            choice = int(input(f"\nSelect profile (1-{len(profiles)}): "))
            if 1 <= choice <= len(profiles):
                selected_profile = profiles[choice - 1]
                success = self.profile_manager.load_profile(selected_profile['name'])
                if success:
                    self.current_profile = selected_profile['name']
                    print(f"✅ Switched to profile: {selected_profile['name']}")
                else:
                    print("❌ Failed to switch profile")
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")

    async def _save_current_profile(self):
        """Save current profile"""
        if not self.current_profile:
            print("❌ No current profile to save")
            return
        
        success = self.profile_manager.save_current_profile(self.current_profile)
        if success:
            print(f"✅ Profile '{self.current_profile}' saved successfully")
        else:
            print("❌ Failed to save profile")

    async def _delete_profile(self):
        """Delete a profile"""
        profiles = self.profile_manager.list_profiles()
        
        if not profiles:
            print("❌ No profiles to delete")
            return
        
        print("\n🗑️ Available Profiles:")
        for i, profile in enumerate(profiles, 1):
            print(f"{i}. {profile['name']}: {profile['description']}")
        
        try:
            choice = int(input(f"\nSelect profile to delete (1-{len(profiles)}): "))
            if 1 <= choice <= len(profiles):
                selected_profile = profiles[choice - 1]
                if selected_profile['name'] == self.current_profile:
                    print("❌ Cannot delete current profile. Switch to another profile first.")
                    return
                
                confirm = input(f"Are you sure you want to delete '{selected_profile['name']}'? (y/N): ").strip().lower()
                if confirm == 'y':
                    success = self.profile_manager.delete_profile(selected_profile['name'])
                    if success:
                        print(f"✅ Profile '{selected_profile['name']}' deleted")
                    else:
                        print("❌ Failed to delete profile")
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")

    async def _view_analysis_history(self):
        """View analysis history"""
        print("\n📚 ANALYSIS HISTORY")
        print("-" * 30)
        
        if not self.conversation_history:
            print("No analysis history available")
            return
        
        for i, entry in enumerate(reversed(self.conversation_history[-10:]), 1):  # Show last 10 entries
            timestamp = entry.get('timestamp', 'Unknown')
            entry_type = entry.get('type', 'Unknown')
            
            if entry_type == 'recommendations':
                print(f"{i}. 📈 Trading Recommendations - {timestamp}")
            elif entry_type == 'specific_analysis':
                ticker = entry.get('ticker', 'Unknown')
                print(f"{i}. 🔍 {ticker} Analysis - {timestamp}")
            else:
                print(f"{i}. 📊 {entry_type.title()} - {timestamp}")

    async def _record_trade_results(self):
        """Record trade results for RL training"""
        print("\n🎓 RECORD TRADE RESULTS")
        print("-" * 30)
        print("This helps train the AI models for better future recommendations.")
        print()
        
        # Show recent recommendations
        recent_recommendations = [
            entry for entry in self.conversation_history 
            if entry.get('type') == 'recommendations'
        ]
        
        if recent_recommendations:
            latest_rec = recent_recommendations[-1]
            recommendations = latest_rec.get('data', [])
            
            print("📈 Recent Recommendations:")
            for rec in recommendations:
                ticker = rec.get('ticker', 'Unknown')
                action = rec.get('action', 'Unknown')
                print(f"  • {ticker}: {action.upper()}")
            print()
        
        # Get trade details
        ticker = input("Enter ticker symbol: ").strip().upper()
        
        if ticker not in ALLOWED_TICKERS:
            print(f"❌ {ticker} is not in the allowed ticker list.")
            return
        
        try:
            action = input("What action did you take? (buy/sell/hold): ").strip().lower()
            if action not in ['buy', 'sell', 'hold']:
                print("❌ Invalid action")
                return
            
            outcome = input("What was the outcome? (profit/loss/neutral): ").strip().lower()
            if outcome not in ['profit', 'loss', 'neutral']:
                print("❌ Invalid outcome")
                return
            
            amount = input("Enter amount (optional, press Enter to skip): ").strip()
            if amount:
                try:
                    amount = float(amount)
                except ValueError:
                    print("❌ Invalid amount")
                    return
            else:
                amount = 0.0
            
            notes = input("Additional notes (optional): ").strip()
            
            # Record the trade result
            trade_result = {
                'timestamp': datetime.now().isoformat(),
                'ticker': ticker,
                'action': action,
                'outcome': outcome,
                'amount': amount,
                'notes': notes,
                'profile': self.current_profile
            }
            
            # Store for RL training
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'type': 'trade_result',
                'data': trade_result
            })
            
            print(f"✅ Trade result recorded for {ticker}")
            print("This data will be used to improve future recommendations.")
            
        except Exception as e:
            self.logger.error(f"Error recording trade result: {str(e)}")
            print(f"❌ Error recording trade result: {str(e)}")

    async def _settings(self):
        """Application settings"""
        print("\n⚙️ SETTINGS")
        print("-" * 20)
        print("1. 📊 View API Status")
        print("2. 🔙 Back to Main Menu")
        print("-" * 20)
        
        try:
            choice = int(input("Select option (1-2): "))
            
            if choice == 1:
                await self._view_api_status()
            elif choice == 2:
                return
            else:
                print("❌ Invalid selection")
                
        except ValueError:
            print("❌ Invalid input")

    async def _view_api_status(self):
        """View API connection status"""
        print("\n📊 API STATUS")
        print("-" * 20)
        
        # Test data pipeline
        try:
            from enhanced_data_pipeline import EnhancedDataPipeline
            data_pipeline = EnhancedDataPipeline()
            
            # Check API availability
            data_sources = {
                'Alpaca API': bool(data_pipeline.alpaca_api_key),
                'News API': bool(data_pipeline.news_api_key),
                'Alpha Vantage': bool(data_pipeline.alpha_vantage_key)
            }
            
            for api_name, available in data_sources.items():
                status = "✅ Available" if available else "❌ Not configured"
                print(f"{api_name}: {status}")
            
            # Test with a sample ticker
            if any(data_sources.values()):
                print(f"\n🔍 Testing data fetch with {ALLOWED_TICKERS[0]}...")
                test_analysis = await data_pipeline.get_comprehensive_analysis(ALLOWED_TICKERS[0], lookback_days=1)
                
                if test_analysis and 'error' not in test_analysis:
                    print("✅ Data fetch successful")
                else:
                    print("❌ Data fetch failed")
            
            await data_pipeline.close()
            
        except Exception as e:
            self.logger.error(f"Error checking API status: {str(e)}")
            print(f"❌ Error checking API status: {str(e)}")

    async def _cleanup(self):
        """Cleanup resources"""
        try:
            if hasattr(self.trading_assistant, 'close'):
                await self.trading_assistant.close()
            self.logger.info("Application cleanup completed")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")

async def main():
    """Main function"""
    app = InvestmentBotApp()
    await app.start()

if __name__ == "__main__":
    asyncio.run(main()) 