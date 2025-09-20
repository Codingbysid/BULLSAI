import os
import sys
import pytest
import asyncio

sys.path.append(os.path.join(os.path.dirname(__file__), '../../Python_RL'))
from portfolio_manager import PortfolioManager

@pytest.fixture
def portfolio_manager():
    return PortfolioManager()

def test_get_available_capital(portfolio_manager):
    assert isinstance(portfolio_manager.get_available_capital(), float)

def test_get_holdings(portfolio_manager):
    assert isinstance(portfolio_manager.get_holdings(), dict)

def test_get_risk_profile(portfolio_manager):
    risk_profile = portfolio_manager.get_risk_profile()
    assert 'total_value' in risk_profile
    assert 'risk_score' in risk_profile

def test_get_state(portfolio_manager):
    state = portfolio_manager.get_state()
    assert 'total_capital' in state
    assert 'available_capital' in state
    assert 'holdings' in state
    assert 'trade_history' in state

@pytest.mark.asyncio
def test_get_portfolio_async(portfolio_manager):
    result = asyncio.run(portfolio_manager.get_portfolio())
    assert 'total_value' in result
    assert 'positions' in result 