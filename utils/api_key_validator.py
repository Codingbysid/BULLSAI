"""
API Key Validation and Security Module
Validates API key formats and implements key rotation tracking
"""

import re
import hashlib
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
import math

from utils.logger import get_logger

class APIKeyValidator:
    """Validates API keys and tracks usage patterns"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.key_patterns = {
            'alpaca': r'^PK[A-Z0-9]{18}$',  # Alpaca API key pattern (updated for actual format)
            'alpaca_secret': r'^[A-Za-z0-9]{40}$',  # Alpaca secret key pattern
            'news_api': r'^[a-f0-9]{32}$',  # News API key pattern
            'alpha_vantage': r'^[A-Z0-9]{16}$',  # Alpha Vantage pattern
            'gemini': r'^AIza[A-Za-z0-9_-]{35}$'  # Google Gemini API key pattern
        }
        
        # Track API key usage for anomaly detection
        self.key_usage_stats = {}
        self.suspicious_usage_threshold = 100  # requests per minute
        
    def validate_api_key_format(self, key_type: str, api_key: str) -> Tuple[bool, str]:
        """
        Validate API key format against known patterns
        
        Args:
            key_type: Type of API key (alpaca, news_api, etc.)
            api_key: The API key to validate
            
        Returns:
            (is_valid, error_message)
        """
        if not api_key or not isinstance(api_key, str):
            return False, "API key is empty or not a string"
        
        # Check for obvious test/placeholder keys
        test_patterns = [
            'your_api_key_here',
            'test_key',
            'fake_key',
            'placeholder',
            'xxx',
            'abc123'
        ]
        
        if api_key.lower() in test_patterns:
            return False, f"API key appears to be a placeholder: {api_key}"
        
        # Check length - API keys should be reasonably long
        if len(api_key) < 16:
            return False, f"API key too short (minimum 16 characters): {len(api_key)}"
        
        # Check for specific format patterns
        if key_type in self.key_patterns:
            pattern = self.key_patterns[key_type]
            if not re.match(pattern, api_key):
                return False, f"API key format invalid for {key_type}"
        
        # Check for common security issues
        if ' ' in api_key:
            return False, "API key contains spaces"
        
        if api_key.startswith('"') or api_key.endswith('"'):
            return False, "API key contains quotes (possible configuration error)"
        
        return True, "Valid"
    
    def validate_all_keys(self, config) -> Dict[str, Dict]:
        """
        Validate all API keys in configuration
        
        Returns:
            Dictionary with validation results for each key
        """
        results = {}
        
        # Alpaca keys (required)
        if hasattr(config, 'ALPACA_API_KEY'):
            is_valid, message = self.validate_api_key_format('alpaca', config.ALPACA_API_KEY)
            results['alpaca_api_key'] = {
                'valid': is_valid,
                'message': message,
                'required': True,
                'configured': bool(config.ALPACA_API_KEY)
            }
        
        if hasattr(config, 'ALPACA_SECRET_KEY'):
            is_valid, message = self.validate_api_key_format('alpaca_secret', config.ALPACA_SECRET_KEY)
            results['alpaca_secret_key'] = {
                'valid': is_valid,
                'message': message,
                'required': True,
                'configured': bool(config.ALPACA_SECRET_KEY)
            }
        
        # Optional keys
        optional_keys = [
            ('NEWS_API_KEY', 'news_api'),
            ('ALPHA_VANTAGE_API_KEY', 'alpha_vantage'),
            ('GEMINI_API_KEY', 'gemini')
        ]
        
        for attr_name, key_type in optional_keys:
            if hasattr(config, attr_name):
                api_key = getattr(config, attr_name)
                if api_key:  # Only validate if key is provided
                    is_valid, message = self.validate_api_key_format(key_type, api_key)
                    results[attr_name.lower()] = {
                        'valid': is_valid,
                        'message': message,
                        'required': False,
                        'configured': True
                    }
                else:
                    results[attr_name.lower()] = {
                        'valid': True,  # Not required, so valid if not provided
                        'message': 'Not configured (optional)',
                        'required': False,
                        'configured': False
                    }
        
        return results
    
    def check_key_entropy(self, api_key: str) -> float:
        """
        Calculate entropy of API key to detect weak keys
        
        Returns:
            Entropy score (higher is better)
        """
        if not api_key:
            return 0.0
        
        # Calculate character frequency
        char_counts = {}
        for char in api_key:
            char_counts[char] = char_counts.get(char, 0) + 1
        
        # Calculate entropy
        length = len(api_key)
        entropy = 0.0
        
        for count in char_counts.values():
            probability = count / length
            if probability > 0:
                entropy -= probability * math.log2(probability)
        
        return entropy
    
    def detect_suspicious_key_usage(self, key_hash: str) -> bool:
        """
        Detect suspicious API key usage patterns
        
        Args:
            key_hash: Hashed version of API key for tracking
            
        Returns:
            True if usage is suspicious
        """
        current_time = time.time()
        current_minute = int(current_time // 60)
        
        if key_hash not in self.key_usage_stats:
            self.key_usage_stats[key_hash] = {}
        
        # Count requests in current minute
        if current_minute not in self.key_usage_stats[key_hash]:
            self.key_usage_stats[key_hash][current_minute] = 0
        
        self.key_usage_stats[key_hash][current_minute] += 1
        
        # Clean old data (keep only last 10 minutes)
        cutoff_minute = current_minute - 10
        for minute in list(self.key_usage_stats[key_hash].keys()):
            if minute < cutoff_minute:
                del self.key_usage_stats[key_hash][minute]
        
        # Check if current minute usage exceeds threshold
        current_usage = self.key_usage_stats[key_hash][current_minute]
        
        if current_usage > self.suspicious_usage_threshold:
            self.logger.warning(f"Suspicious API key usage detected: {current_usage} requests in current minute")
            return True
        
        return False
    
    def hash_api_key(self, api_key: str) -> str:
        """
        Create a hash of API key for tracking without storing the actual key
        
        Returns:
            SHA256 hash of the API key
        """
        if not api_key:
            return ""
        
        return hashlib.sha256(api_key.encode()).hexdigest()[:16]  # First 16 chars for brevity
    
    def generate_security_report(self, config) -> Dict:
        """
        Generate comprehensive security report for API keys
        
        Returns:
            Security report with recommendations
        """
        validation_results = self.validate_all_keys(config)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_keys_checked': len(validation_results),
            'valid_keys': sum(1 for r in validation_results.values() if r['valid']),
            'invalid_keys': sum(1 for r in validation_results.values() if not r['valid']),
            'missing_required_keys': [],
            'weak_keys': [],
            'recommendations': [],
            'overall_score': 0.0,
            'details': validation_results
        }
        
        # Check for missing required keys
        for key_name, details in validation_results.items():
            if details['required'] and not details['configured']:
                report['missing_required_keys'].append(key_name)
            elif details['configured'] and not details['valid']:
                report['weak_keys'].append(key_name)
        
        # Generate recommendations
        if report['missing_required_keys']:
            report['recommendations'].append("Configure missing required API keys")
        
        if report['weak_keys']:
            report['recommendations'].append("Replace weak or invalid API keys")
        
        # Check entropy for configured keys
        for attr_name in ['ALPACA_API_KEY', 'ALPACA_SECRET_KEY', 'NEWS_API_KEY', 'ALPHA_VANTAGE_API_KEY', 'GEMINI_API_KEY']:
            if hasattr(config, attr_name):
                api_key = getattr(config, attr_name)
                if api_key:
                    entropy = self.check_key_entropy(api_key)
                    if entropy < 3.0:  # Low entropy threshold
                        report['weak_keys'].append(f"{attr_name} (low entropy)")
                        report['recommendations'].append(f"Consider regenerating {attr_name} for better security")
        
        # Calculate overall score
        if report['total_keys_checked'] > 0:
            base_score = (report['valid_keys'] / report['total_keys_checked']) * 100
            
            # Deduct points for missing required keys
            if report['missing_required_keys']:
                base_score -= len(report['missing_required_keys']) * 30
            
            # Deduct points for weak keys
            if report['weak_keys']:
                base_score -= len(report['weak_keys']) * 10
            
            report['overall_score'] = max(0, base_score)
        
        return report

# Global validator instance
api_key_validator = APIKeyValidator()
