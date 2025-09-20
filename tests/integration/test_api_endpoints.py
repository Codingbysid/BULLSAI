import os
import sys
import pytest
from flask import Flask
from flask.testing import FlaskClient

sys.path.append(os.path.join(os.path.dirname(__file__), '../../trading-platform/backend'))
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client: FlaskClient):
    response = client.get('/api/health')
    assert response.status_code == 200
    assert b'OK' in response.data or b'health' in response.data

def test_portfolio_endpoint(client: FlaskClient):
    user_id = 'test_user'
    response = client.get(f'/api/portfolio/{user_id}')
    assert response.status_code in (200, 404)  # 404 if not created yet

def test_recommendations_generate(client: FlaskClient):
    response = client.post('/api/recommendations/generate', json={"user_id": "test_user", "tickers": ["AAPL"]})
    assert response.status_code in (200, 400)

def test_trade_record(client: FlaskClient):
    trade = {"user_id": "test_user", "ticker": "AAPL", "shares": 5, "price": 160.0, "type": "buy"}
    response = client.post('/api/trade/record', json=trade)
    assert response.status_code in (200, 400)

def test_profile_endpoint(client: FlaskClient):
    user_id = 'test_user'
    response = client.get(f'/api/profile/{user_id}')
    assert response.status_code in (200, 404) 