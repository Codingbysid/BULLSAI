'use client'

import React, { useState, useEffect } from 'react'
import { useSecurity } from './SecurityProvider'

interface SecurityEvent {
  timestamp: string
  event: string
  details?: any
}

interface SecurityStatus {
  isSecure: boolean
  totalEvents: number
  suspiciousEvents: number
  lastEvent?: SecurityEvent
}

export const SecurityDashboard: React.FC = () => {
  const { isSecure, logSecurityEvent } = useSecurity()
  const [securityEvents, setSecurityEvents] = useState<SecurityEvent[]>([])
  const [securityStatus, setSecurityStatus] = useState<SecurityStatus>({
    isSecure: true,
    totalEvents: 0,
    suspiciousEvents: 0,
  })
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    // Simulate security events for demonstration
    const interval = setInterval(() => {
      const mockEvents = [
        { timestamp: new Date().toISOString(), event: 'security_scan_completed', details: { scanType: 'xss_detection' } },
        { timestamp: new Date().toISOString(), event: 'input_validation_passed', details: { field: 'ticker_symbol' } },
        { timestamp: new Date().toISOString(), event: 'rate_limit_check', details: { endpoint: '/api/portfolio' } },
      ]

      const randomEvent = mockEvents[Math.floor(Math.random() * mockEvents.length)]
      logSecurityEvent(randomEvent.event, randomEvent.details)
    }, 10000) // Every 10 seconds

    return () => clearInterval(interval)
  }, [logSecurityEvent])

  useEffect(() => {
    // Update security status
    const suspiciousEventTypes = ['xss_attempt_detected', 'suspicious_script_detected', 'suspicious_network_request']
    const suspiciousCount = securityEvents.filter(event => 
      suspiciousEventTypes.includes(event.event)
    ).length

    setSecurityStatus({
      isSecure,
      totalEvents: securityEvents.length,
      suspiciousEvents: suspiciousCount,
      lastEvent: securityEvents[securityEvents.length - 1],
    })
  }, [securityEvents, isSecure])

  const getEventIcon = (eventType: string) => {
    switch (eventType) {
      case 'xss_attempt_detected':
        return '🚨'
      case 'suspicious_script_detected':
        return '⚠️'
      case 'input_validation_passed':
        return '✅'
      case 'security_scan_completed':
        return '🔍'
      case 'rate_limit_check':
        return '⏱️'
      default:
        return 'ℹ️'
    }
  }

  const getEventColor = (eventType: string) => {
    if (eventType.includes('xss') || eventType.includes('suspicious')) {
      return 'text-red-600 bg-red-50 border-red-200'
    }
    if (eventType.includes('validation') || eventType.includes('scan')) {
      return 'text-green-600 bg-green-50 border-green-200'
    }
    return 'text-blue-600 bg-blue-50 border-blue-200'
  }

  if (!isVisible) {
    return (
      <button
        onClick={() => setIsVisible(true)}
        className="fixed bottom-4 right-4 bg-blue-600 text-white p-3 rounded-full shadow-lg hover:bg-blue-700 transition-colors"
        title="Security Dashboard"
      >
        🔒
      </button>
    )
  }

  return (
    <div className="fixed bottom-4 right-4 w-96 bg-white border border-gray-200 rounded-lg shadow-xl z-50">
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Security Dashboard</h3>
          <button
            onClick={() => setIsVisible(false)}
            className="text-gray-400 hover:text-gray-600"
          >
            ✕
          </button>
        </div>
      </div>

      <div className="p-4">
        {/* Security Status */}
        <div className="mb-4">
          <div className="flex items-center space-x-2 mb-2">
            <div className={`w-3 h-3 rounded-full ${securityStatus.isSecure ? 'bg-green-500' : 'bg-red-500'}`}></div>
            <span className="text-sm font-medium">
              {securityStatus.isSecure ? 'Secure' : 'Security Alert'}
            </span>
          </div>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-600">Total Events:</span>
              <span className="ml-2 font-medium">{securityStatus.totalEvents}</span>
            </div>
            <div>
              <span className="text-gray-600">Suspicious:</span>
              <span className={`ml-2 font-medium ${securityStatus.suspiciousEvents > 0 ? 'text-red-600' : 'text-green-600'}`}>
                {securityStatus.suspiciousEvents}
              </span>
            </div>
          </div>
        </div>

        {/* Recent Events */}
        <div>
          <h4 className="text-sm font-medium text-gray-900 mb-2">Recent Security Events</h4>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {securityEvents.slice(-5).reverse().map((event, index) => (
              <div
                key={index}
                className={`p-2 rounded border text-xs ${getEventColor(event.event)}`}
              >
                <div className="flex items-center space-x-2">
                  <span>{getEventIcon(event.event)}</span>
                  <span className="font-medium">{event.event}</span>
                </div>
                <div className="text-gray-600 mt-1">
                  {new Date(event.timestamp).toLocaleTimeString()}
                </div>
                {event.details && (
                  <div className="text-gray-500 mt-1">
                    {Object.entries(event.details).map(([key, value]) => (
                      <div key={key}>
                        {key}: {String(value)}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {securityEvents.length === 0 && (
              <div className="text-gray-500 text-xs text-center py-4">
                No security events recorded
              </div>
            )}
          </div>
        </div>

        {/* Security Tips */}
        <div className="mt-4 p-3 bg-blue-50 rounded border border-blue-200">
          <h4 className="text-sm font-medium text-blue-900 mb-2">Security Tips</h4>
          <ul className="text-xs text-blue-800 space-y-1">
            <li>• All inputs are validated and sanitized</li>
            <li>• XSS protection is active</li>
            <li>• Rate limiting prevents abuse</li>
            <li>• Security events are logged</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

// Security Status Indicator Component
export const SecurityStatusIndicator: React.FC = () => {
  const { isSecure } = useSecurity()

  return (
    <div className="flex items-center space-x-2">
      <div className={`w-2 h-2 rounded-full ${isSecure ? 'bg-green-500' : 'bg-red-500'}`}></div>
      <span className="text-xs text-gray-600">
        {isSecure ? 'Secure' : 'Security Alert'}
      </span>
    </div>
  )
}

// Security Event Logger Component
export const SecurityEventLogger: React.FC<{ events: SecurityEvent[] }> = ({ events }) => {
  return (
    <div className="bg-gray-50 p-4 rounded-lg">
      <h3 className="text-lg font-semibold mb-4">Security Event Log</h3>
      <div className="space-y-2 max-h-64 overflow-y-auto">
        {events.map((event, index) => (
          <div key={index} className="bg-white p-3 rounded border">
            <div className="flex items-center justify-between">
              <span className="font-medium text-sm">{event.event}</span>
              <span className="text-xs text-gray-500">
                {new Date(event.timestamp).toLocaleString()}
              </span>
            </div>
            {event.details && (
              <pre className="text-xs text-gray-600 mt-1 overflow-x-auto">
                {JSON.stringify(event.details, null, 2)}
              </pre>
            )}
          </div>
        ))}
      </div>
    </div>
  )
} 