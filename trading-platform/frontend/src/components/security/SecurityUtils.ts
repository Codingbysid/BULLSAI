export class SecurityUtils {
  private securityEvents: Array<{ timestamp: string; event: string; details?: any }> = []
  private maxEvents = 1000

  constructor() {
    // Initialize security monitoring
    this.setupSecurityMonitoring()
  }

  private setupSecurityMonitoring() {
    // Monitor for console errors that might indicate security issues
    if (typeof window !== 'undefined') {
      const originalConsoleError = console.error
      console.error = (...args) => {
        this.logEvent('console_error', { message: args.join(' ') })
        originalConsoleError.apply(console, args)
      }

      // Monitor for suspicious DOM modifications
      this.monitorDOMModifications()
      
      // Monitor for suspicious network requests
      this.monitorNetworkRequests()
    }
  }

  private monitorDOMModifications() {
    if (typeof window !== 'undefined') {
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
          if (mutation.type === 'childList') {
            mutation.addedNodes.forEach((node) => {
              if (node.nodeType === Node.ELEMENT_NODE) {
                const element = node as Element
                // Check for suspicious script tags
                if (element.tagName === 'SCRIPT' && element.getAttribute('src')) {
                  const src = element.getAttribute('src')!
                  if (!this.isAllowedScript(src)) {
                    this.logEvent('suspicious_script_detected', { src })
                  }
                }
              }
            })
          }
        })
      })

      observer.observe(document.body, {
        childList: true,
        subtree: true,
      })
    }
  }

  private monitorNetworkRequests() {
    if (typeof window !== 'undefined') {
      const originalFetch = window.fetch
      window.fetch = async (...args) => {
        let url: string
        if (typeof args[0] === 'string') {
          url = args[0]
        } else if (args[0] instanceof Request) {
          url = args[0].url
        } else {
          url = args[0].toString()
        }
        
        if (this.isSuspiciousURL(url)) {
          this.logEvent('suspicious_network_request', { url })
        }
        return originalFetch.apply(window, args)
      }
    }
  }

  private isAllowedScript(src: string): boolean {
    const allowedDomains = [
      'cdn.jsdelivr.net',
      'unpkg.com',
      'fonts.googleapis.com',
      'fonts.gstatic.com',
      'localhost',
      '127.0.0.1',
    ]
    
    try {
      const url = new URL(src)
      return allowedDomains.some(domain => url.hostname.includes(domain))
    } catch {
      return false
    }
  }

  private isSuspiciousURL(url: string): boolean {
    const suspiciousPatterns = [
      /javascript:/i,
      /data:text\/html/i,
      /vbscript:/i,
      /onload=/i,
      /onerror=/i,
    ]
    
    return suspiciousPatterns.some(pattern => pattern.test(url))
  }

  public checkForVulnerabilities(): void {
    // Check for common client-side vulnerabilities
    const vulnerabilities: string[] = []

    // Check for localStorage/sessionStorage availability
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem('security_test', 'test')
        localStorage.removeItem('security_test')
      } catch {
        vulnerabilities.push('localStorage_not_available')
      }
    }

    // Check for secure context
    if (typeof window !== 'undefined' && !window.isSecureContext) {
      vulnerabilities.push('not_secure_context')
    }

    // Log vulnerabilities if found
    if (vulnerabilities.length > 0) {
      this.logEvent('vulnerabilities_detected', { vulnerabilities })
    }
  }

  public logEvent(event: string, details?: any): void {
    const eventLog = {
      timestamp: new Date().toISOString(),
      event,
      details,
    }

    this.securityEvents.push(eventLog)

    // Keep only the last maxEvents
    if (this.securityEvents.length > this.maxEvents) {
      this.securityEvents = this.securityEvents.slice(-this.maxEvents)
    }

    // Log to console in development
    if (process.env.NODE_ENV === 'development') {
      console.log('Security Event:', eventLog)
    }

    // In production, you might want to send this to a security monitoring service
    if (process.env.NODE_ENV === 'production') {
      this.sendToSecurityService(eventLog)
    }
  }

  private async sendToSecurityService(eventLog: any): Promise<void> {
    try {
      // Send to your security monitoring endpoint
      await fetch('/api/security/log', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(eventLog),
      })
    } catch (error) {
      // Fallback to console if security service is unavailable
      console.error('Failed to send security event:', error)
    }
  }

  public getSecurityEvents(): Array<{ timestamp: string; event: string; details?: any }> {
    return [...this.securityEvents]
  }

  public clearSecurityEvents(): void {
    this.securityEvents = []
  }
} 