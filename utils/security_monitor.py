"""
Security Monitoring Module
Provides real-time security monitoring, alerting, and status tracking
"""

import asyncio
import time
import json
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging

from utils.logger import get_logger
from utils.security_integration import get_security_integration

class SecurityLevel(Enum):
    """Security alert levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SecurityEvent:
    """Security event data structure"""
    timestamp: datetime
    event_type: str
    level: SecurityLevel
    description: str
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)

@dataclass
class SecurityAlert:
    """Security alert data structure"""
    timestamp: datetime
    alert_type: str
    level: SecurityLevel
    message: str
    action_required: bool = False
    resolved: bool = False
    resolution_time: Optional[datetime] = None

class SecurityMonitor:
    """Real-time security monitoring and alerting system"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.security_integration = get_security_integration()
        
        # Event tracking
        self.security_events: List[SecurityEvent] = []
        self.active_alerts: List[SecurityAlert] = []
        self.resolved_alerts: List[SecurityAlert] = []
        
        # Monitoring thresholds
        self.thresholds = {
            'failed_attempts': 5,
            'suspicious_activities': 3,
            'rate_limit_violations': 10,
            'api_usage_anomalies': 2
        }
        
        # Alert handlers
        self.alert_handlers: List[Callable] = []
        
        # Monitoring state
        self.is_monitoring = False
        self.monitoring_task = None
        
        self.logger.info("Security Monitor initialized")
    
    async def start_monitoring(self):
        """Start continuous security monitoring"""
        try:
            if self.is_monitoring:
                return
            
            self.is_monitoring = True
            self.monitoring_task = asyncio.create_task(self._monitoring_loop())
            self.logger.info("Security monitoring started")
            
        except Exception as e:
            self.logger.error(f"Error starting security monitoring: {str(e)}")
            self.is_monitoring = False
    
    async def stop_monitoring(self):
        """Stop security monitoring"""
        try:
            self.is_monitoring = False
            if self.monitoring_task:
                self.monitoring_task.cancel()
                try:
                    await self.monitoring_task
                except asyncio.CancelledError:
                    pass
            self.logger.info("Security monitoring stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping security monitoring: {str(e)}")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                # Check for security violations
                await self._check_security_violations()
                
                # Check for suspicious patterns
                await self._check_suspicious_patterns()
                
                # Check API usage anomalies
                await self._check_api_anomalies()
                
                # Clean up old events
                await self._cleanup_old_events()
                
                # Wait before next check
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                self.logger.error(f"Error in security monitoring loop: {str(e)}")
                await asyncio.sleep(60)  # Wait longer on error
    
    async def _check_security_violations(self):
        """Check for security violations"""
        try:
            security_report = self.security_integration.get_security_report()
            
            # Check failed attempts
            failed_attempts = security_report.get('security_manager', {}).get('failed_attempts', 0)
            if failed_attempts > self.thresholds['failed_attempts']:
                await self._create_alert(
                    "high_failed_attempts",
                    SecurityLevel.HIGH,
                    f"High number of failed attempts detected: {failed_attempts}",
                    action_required=True
                )
            
            # Check suspicious activities
            suspicious_count = len(security_report.get('security_manager', {}).get('suspicious_activities', []))
            if suspicious_count > self.thresholds['suspicious_activities']:
                await self._create_alert(
                    "suspicious_activities",
                    SecurityLevel.MEDIUM,
                    f"Multiple suspicious activities detected: {suspicious_count}",
                    action_required=True
                )
                
        except Exception as e:
            self.logger.error(f"Error checking security violations: {str(e)}")
            # Create alert for monitoring failure
            await self._create_alert(
                "monitoring_failure",
                SecurityLevel.MEDIUM,
                f"Security monitoring check failed: {str(e)}",
                action_required=False
            )
    
    async def _check_suspicious_patterns(self):
        """Check for suspicious patterns in recent events"""
        try:
            recent_events = [
                event for event in self.security_events
                if event.timestamp > datetime.now() - timedelta(minutes=5)
            ]
            
            # Check for rapid-fire requests
            user_events = {}
            for event in recent_events:
                if event.user_id:
                    if event.user_id not in user_events:
                        user_events[event.user_id] = []
                    user_events[event.user_id].append(event)
            
            for user_id, events in user_events.items():
                if len(events) > 20:  # More than 20 events in 5 minutes
                    await self._create_alert(
                        "rapid_fire_requests",
                        SecurityLevel.HIGH,
                        f"Rapid-fire requests detected from user {user_id}: {len(events)} events",
                        action_required=True
                    )
                    
        except Exception as e:
            self.logger.error(f"Error checking suspicious patterns: {str(e)}")
            # Create alert for monitoring failure
            await self._create_alert(
                "pattern_monitoring_failure",
                SecurityLevel.MEDIUM,
                f"Suspicious pattern monitoring failed: {str(e)}",
                action_required=False
            )
    
    async def _check_api_anomalies(self):
        """Check for API usage anomalies"""
        try:
            # This would integrate with the API key validator
            # For now, we'll check the security report
            security_report = self.security_integration.get_security_report()
            
            # Check for blocked users
            blocked_users = security_report.get('blocked_users', 0)
            if blocked_users > 0:
                await self._create_alert(
                    "blocked_users",
                    SecurityLevel.MEDIUM,
                    f"Users currently blocked: {blocked_users}",
                    action_required=False
                )
                
        except Exception as e:
            self.logger.error(f"Error checking API anomalies: {str(e)}")
            # Create alert for monitoring failure
            await self._create_alert(
                "api_monitoring_failure",
                SecurityLevel.MEDIUM,
                f"API anomaly monitoring failed: {str(e)}",
                action_required=False
            )
    
    async def _cleanup_old_events(self):
        """Clean up old security events and alerts"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=24)
            
            # Clean up old events
            self.security_events = [
                event for event in self.security_events
                if event.timestamp > cutoff_time
            ]
            
            # Clean up old resolved alerts
            self.resolved_alerts = [
                alert for alert in self.resolved_alerts
                if alert.timestamp > cutoff_time
            ]
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old events: {str(e)}")
    
    async def _create_alert(self, alert_type: str, level: SecurityLevel, message: str, action_required: bool = False):
        """Create a new security alert"""
        try:
            alert = SecurityAlert(
                timestamp=datetime.now(),
                alert_type=alert_type,
                level=level,
                message=message,
                action_required=action_required
            )
            
            self.active_alerts.append(alert)
            
            # Log the alert
            self.logger.warning(f"Security Alert [{level.value.upper()}]: {message}")
            
            # Notify alert handlers
            for handler in self.alert_handlers:
                try:
                    await handler(alert)
                except Exception as e:
                    self.logger.error(f"Error in alert handler: {str(e)}")
                    
        except Exception as e:
            self.logger.error(f"Error creating security alert: {str(e)}")
    
    def record_event(self, event_type: str, level: SecurityLevel, description: str, 
                    user_id: Optional[str] = None, ip_address: Optional[str] = None, 
                    details: Optional[Dict] = None):
        """Record a security event"""
        try:
            event = SecurityEvent(
                timestamp=datetime.now(),
                event_type=event_type,
                level=level,
                description=description,
                user_id=user_id,
                ip_address=ip_address,
                details=details
            )
            
            self.security_events.append(event)
            
            # Log the event
            log_level = {
                SecurityLevel.LOW: logging.INFO,
                SecurityLevel.MEDIUM: logging.WARNING,
                SecurityLevel.HIGH: logging.ERROR,
                SecurityLevel.CRITICAL: logging.CRITICAL
            }.get(level, logging.INFO)
            
            self.logger.log(log_level, f"Security Event [{level.value.upper()}]: {description}")
            
        except Exception as e:
            self.logger.error(f"Error recording security event: {str(e)}")
    
    def add_alert_handler(self, handler: Callable):
        """Add an alert handler function"""
        self.alert_handlers.append(handler)
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get current security status"""
        try:
            # Safely get blocked users count
            blocked_users_count = 0
            if hasattr(self.security_integration, 'blocked_users'):
                blocked_users_count = len(self.security_integration.blocked_users)
            
            # Safely get recent events
            recent_events = []
            try:
                recent_events = [
                    event.to_dict() for event in self.security_events[-10:]  # Last 10 events
                ]
            except Exception as e:
                self.logger.warning(f"Error processing recent events: {str(e)}")
            
            # Safely get active alerts
            active_alerts_data = []
            try:
                active_alerts_data = [
                    {
                        'timestamp': alert.timestamp.isoformat(),
                        'type': alert.alert_type,
                        'level': alert.level.value,
                        'message': alert.message,
                        'action_required': alert.action_required
                    }
                    for alert in self.active_alerts
                ]
            except Exception as e:
                self.logger.warning(f"Error processing active alerts: {str(e)}")
            
            return {
                'monitoring_active': self.is_monitoring,
                'total_events': len(self.security_events),
                'active_alerts': len(self.active_alerts),
                'resolved_alerts': len(self.resolved_alerts),
                'blocked_users': blocked_users_count,
                'recent_events': recent_events,
                'active_alerts': active_alerts_data,
                'security_score': self._calculate_security_score()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting security status: {str(e)}")
            return {
                'monitoring_active': False,
                'total_events': 0,
                'active_alerts': 0,
                'resolved_alerts': 0,
                'blocked_users': 0,
                'recent_events': [],
                'active_alerts': [],
                'security_score': 50
            }
    
    def _calculate_security_score(self) -> int:
        """Calculate overall security score (0-100)"""
        try:
            score = 100
            
            # Deduct points for active alerts
            for alert in self.active_alerts:
                if alert.level == SecurityLevel.CRITICAL:
                    score -= 20
                elif alert.level == SecurityLevel.HIGH:
                    score -= 10
                elif alert.level == SecurityLevel.MEDIUM:
                    score -= 5
                elif alert.level == SecurityLevel.LOW:
                    score -= 2
            
            # Deduct points for blocked users
            blocked_users_count = len(self.security_integration.blocked_users) if hasattr(self.security_integration, 'blocked_users') else 0
            score -= blocked_users_count * 5
            
            # Deduct points for recent suspicious events
            recent_suspicious = len([
                event for event in self.security_events
                if event.timestamp > datetime.now() - timedelta(hours=1) and
                event.level in [SecurityLevel.HIGH, SecurityLevel.CRITICAL]
            ])
            score -= recent_suspicious * 3
            
            # Ensure score is within bounds
            return max(0, min(100, int(score)))
            
        except Exception as e:
            self.logger.error(f"Error calculating security score: {str(e)}")
            return 50  # Return neutral score on error
    
    def resolve_alert(self, alert_type: str, resolution_message: str = "Alert resolved"):
        """Mark an alert as resolved"""
        try:
            for alert in self.active_alerts:
                if alert.alert_type == alert_type and not alert.resolved:
                    alert.resolved = True
                    alert.resolution_time = datetime.now()
                    self.resolved_alerts.append(alert)
                    self.active_alerts.remove(alert)
                    self.logger.info(f"Alert resolved: {alert_type} - {resolution_message}")
                    break
                    
        except Exception as e:
            self.logger.error(f"Error resolving alert {alert_type}: {str(e)}")
    
    def get_security_report(self) -> Dict[str, Any]:
        """Generate comprehensive security report"""
        try:
            # Safely get security integration report
            security_integration_report = {}
            try:
                security_integration_report = self.security_integration.get_security_report()
            except Exception as e:
                self.logger.warning(f"Error getting security integration report: {str(e)}")
                security_integration_report = {'error': str(e)}
            
            return {
                'status': self.get_security_status(),
                'security_integration': security_integration_report,
                'thresholds': self.thresholds,
                'monitoring_config': {
                    'is_monitoring': self.is_monitoring,
                    'alert_handlers': len(self.alert_handlers)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error generating security report: {str(e)}")
            return {
                'status': {
                    'monitoring_active': False,
                    'total_events': 0,
                    'active_alerts': 0,
                    'resolved_alerts': 0,
                    'blocked_users': 0,
                    'recent_events': [],
                    'active_alerts': [],
                    'security_score': 50
                },
                'security_integration': {'error': 'Security integration unavailable'},
                'thresholds': self.thresholds,
                'monitoring_config': {
                    'is_monitoring': False,
                    'alert_handlers': 0
                }
            }

# Global security monitor instance
security_monitor = SecurityMonitor()

def get_security_monitor() -> SecurityMonitor:
    """Get the global security monitor instance"""
    return security_monitor

async def initialize_security_monitoring():
    """Initialize and start security monitoring"""
    monitor = get_security_monitor()
    await monitor.start_monitoring()
    return monitor 