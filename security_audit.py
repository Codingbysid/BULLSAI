#!/usr/bin/env python3
"""
Security Audit Script for AI Trading Platform
Checks security configuration and identifies potential vulnerabilities
"""

import os
import json
import hashlib
import requests
from datetime import datetime
from typing import Dict, List, Any
import sqlite3
import redis

class SecurityAuditor:
    """Security audit system"""
    
    def __init__(self):
        self.audit_results = {
            'timestamp': datetime.utcnow().isoformat(),
            'overall_score': 0,
            'issues': [],
            'warnings': [],
            'recommendations': []
        }
    
    def run_full_audit(self) -> Dict[str, Any]:
        """Run complete security audit"""
        print("🔒 Running Security Audit...")
        
        self._check_environment_variables()
        self._check_api_keys()
        self._check_database_security()
        self._check_redis_security()
        self._check_file_permissions()
        self._check_network_security()
        self._calculate_score()
        
        return self.audit_results
    
    def _check_environment_variables(self):
        """Check environment variable security"""
        print("  📋 Checking environment variables...")
        
        # Check for hardcoded secrets
        sensitive_vars = [
            'JWT_SECRET', 'ALPACA_SECRET_KEY', 'REDIS_PASSWORD',
            'SUPABASE_SERVICE_ROLE_KEY'
        ]
        
        for var in sensitive_vars:
            value = os.getenv(var)
            if value:
                if value in ['your-secret-key-here', 'your-secret-key-change-in-production']:
                    self.audit_results['issues'].append({
                        'type': 'hardcoded_secret',
                        'variable': var,
                        'severity': 'high',
                        'description': f'Default secret value for {var}'
                    })
                elif len(value) < 16:
                    self.audit_results['warnings'].append({
                        'type': 'weak_secret',
                        'variable': var,
                        'severity': 'medium',
                        'description': f'Weak secret for {var} (too short)'
                    })
            else:
                self.audit_results['warnings'].append({
                    'type': 'missing_secret',
                    'variable': var,
                    'severity': 'medium',
                    'description': f'Missing {var}'
                })
    
    def _check_api_keys(self):
        """Check API key configuration"""
        print("  🔑 Checking API keys...")
        
        api_keys = {
            'ALPACA_API_KEY': 'Trading API',
            'NEWS_API_KEY': 'News API',
            'ALPHA_VANTAGE_API_KEY': 'Alpha Vantage',
            'GEMINI_API_KEY': 'Google Gemini'
        }
        
        for key, service in api_keys.items():
            value = os.getenv(key)
            if not value:
                self.audit_results['warnings'].append({
                    'type': 'missing_api_key',
                    'service': service,
                    'severity': 'medium',
                    'description': f'Missing {service} API key'
                })
            elif value in ['your-api-key', 'your-alpaca-api-key']:
                self.audit_results['issues'].append({
                    'type': 'default_api_key',
                    'service': service,
                    'severity': 'high',
                    'description': f'Default API key for {service}'
                })
    
    def _check_database_security(self):
        """Check database security"""
        print("  🗄️  Checking database security...")
        
        db_path = os.getenv('SQLITE_DATABASE_PATH', 'data/trading_assistant.db')
        
        if os.path.exists(db_path):
            # Check file permissions
            stat = os.stat(db_path)
            if stat.st_mode & 0o777 != 0o600:
                self.audit_results['warnings'].append({
                    'type': 'database_permissions',
                    'severity': 'medium',
                    'description': 'Database file has overly permissive permissions'
                })
            
            # Check for sensitive data exposure
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                sensitive_tables = ['users', 'passwords', 'api_keys', 'secrets']
                for table in tables:
                    if any(sensitive in table[0].lower() for sensitive in sensitive_tables):
                        self.audit_results['warnings'].append({
                            'type': 'sensitive_table',
                            'table': table[0],
                            'severity': 'medium',
                            'description': f'Potentially sensitive table: {table[0]}'
                        })
                
                conn.close()
            except Exception as e:
                self.audit_results['warnings'].append({
                    'type': 'database_access',
                    'severity': 'low',
                    'description': f'Could not access database: {e}'
                })
    
    def _check_redis_security(self):
        """Check Redis security"""
        print("  🔴 Checking Redis security...")
        
        try:
            redis_client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                password=os.getenv('REDIS_PASSWORD'),
                socket_timeout=5
            )
            redis_client.ping()
            
            # Check if Redis requires authentication
            if not os.getenv('REDIS_PASSWORD'):
                self.audit_results['warnings'].append({
                    'type': 'redis_auth',
                    'severity': 'medium',
                    'description': 'Redis not configured with password'
                })
                
        except Exception as e:
            self.audit_results['warnings'].append({
                'type': 'redis_connection',
                'severity': 'low',
                'description': f'Could not connect to Redis: {e}'
            })
    
    def _check_file_permissions(self):
        """Check file permissions"""
        print("  📁 Checking file permissions...")
        
        sensitive_files = [
            '.env', '.env.local', 'production.env',
            'data/trading_assistant.db', 'audit.log'
        ]
        
        for file_path in sensitive_files:
            if os.path.exists(file_path):
                stat = os.stat(file_path)
                if stat.st_mode & 0o777 != 0o600:
                    self.audit_results['warnings'].append({
                        'type': 'file_permissions',
                        'file': file_path,
                        'severity': 'medium',
                        'description': f'File {file_path} has overly permissive permissions'
                    })
    
    def _check_network_security(self):
        """Check network security"""
        print("  🌐 Checking network security...")
        
        # Check if HTTPS is configured
        if not os.getenv('HTTPS_ENABLED', 'false').lower() == 'true':
            self.audit_results['recommendations'].append({
                'type': 'https_enforcement',
                'severity': 'high',
                'description': 'Enable HTTPS in production'
            })
        
        # Check CORS configuration
        cors_origins = os.getenv('CORS_ORIGINS', '*')
        if cors_origins == '*':
            self.audit_results['warnings'].append({
                'type': 'cors_configuration',
                'severity': 'medium',
                'description': 'CORS allows all origins (*)'
            })
    
    def _calculate_score(self):
        """Calculate overall security score"""
        print("  📊 Calculating security score...")
        
        total_issues = len(self.audit_results['issues'])
        total_warnings = len(self.audit_results['warnings'])
        
        # Base score starts at 100
        score = 100
        
        # Deduct points for issues (high severity)
        score -= total_issues * 15
        
        # Deduct points for warnings (medium severity)
        score -= total_warnings * 5
        
        # Ensure score doesn't go below 0
        score = max(0, score)
        
        self.audit_results['overall_score'] = score
        
        # Add recommendations based on score
        if score < 50:
            self.audit_results['recommendations'].append({
                'type': 'critical_review',
                'severity': 'high',
                'description': 'Critical security review required'
            })
        elif score < 80:
            self.audit_results['recommendations'].append({
                'type': 'security_improvement',
                'severity': 'medium',
                'description': 'Security improvements recommended'
            })
    
    def generate_report(self) -> str:
        """Generate security audit report"""
        report = f"""
🔒 SECURITY AUDIT REPORT
{'='*50}

📅 Timestamp: {self.audit_results['timestamp']}
📊 Overall Score: {self.audit_results['overall_score']}/100

🚨 CRITICAL ISSUES ({len(self.audit_results['issues'])})
{'-'*30}
"""
        
        for issue in self.audit_results['issues']:
            report += f"• {issue['description']} (Severity: {issue['severity']})\n"
        
        report += f"""
⚠️  WARNINGS ({len(self.audit_results['warnings'])})
{'-'*20}
"""
        
        for warning in self.audit_results['warnings']:
            report += f"• {warning['description']} (Severity: {warning['severity']})\n"
        
        report += f"""
💡 RECOMMENDATIONS ({len(self.audit_results['recommendations'])})
{'-'*30}
"""
        
        for rec in self.audit_results['recommendations']:
            report += f"• {rec['description']} (Priority: {rec['severity']})\n"
        
        return report

def main():
    """Run security audit"""
    auditor = SecurityAuditor()
    results = auditor.run_full_audit()
    
    print("\n" + auditor.generate_report())
    
    # Save results to file
    with open('security_audit_report.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: security_audit_report.json")
    
    if results['overall_score'] < 70:
        print("❌ Security score is below recommended threshold!")
        return 1
    else:
        print("✅ Security audit completed successfully!")
        return 0

if __name__ == "__main__":
    exit(main()) 