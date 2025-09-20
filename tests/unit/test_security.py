import os
import sys
import pytest
from datetime import datetime, timedelta

sys.path.append(os.path.join(os.path.dirname(__file__), '../../utils'))
from security import SecurityManager

@pytest.fixture
def security_manager():
    return SecurityManager()

def test_input_validation(security_manager):
    valid_input = 'AAPL'
    is_valid, sanitized = security_manager.validate_input(valid_input, input_type='ticker')
    assert is_valid is True
    invalid_input = 'AAPL; DROP TABLE'
    is_valid, sanitized = security_manager.validate_input(invalid_input, input_type='ticker')
    assert is_valid is False

def test_rate_limiting(security_manager):
    user_id = 'test_user'
    for _ in range(5):
        allowed = security_manager.check_rate_limit(user_id)
        assert allowed is True
    # Simulate exceeding rate limit
    for _ in range(100):
        security_manager.check_rate_limit(user_id)
    allowed = security_manager.check_rate_limit(user_id)
    assert allowed is False

def test_record_suspicious_activity(security_manager):
    suspicious_input = 'DROP TABLE users;'
    security_manager.record_suspicious_activity('suspicious_input', suspicious_input)
    assert len(security_manager.suspicious_activities) > 0 