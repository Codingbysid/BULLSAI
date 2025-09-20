export class InputValidator {
  private readonly patterns = {
    email: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
    ticker: /^[A-Z]{1,5}$/,
    number: /^[0-9]+(\.[0-9]+)?$/,
    text: /^[a-zA-Z0-9\s\-_.,!?()]+$/,
  }

  private readonly maxLengths = {
    email: 254,
    ticker: 5,
    number: 20,
    text: 1000,
  }

  private readonly suspiciousPatterns = [
    /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi,
    /javascript:/gi,
    /vbscript:/gi,
    /on\w+\s*=/gi,
    /data:text\/html/gi,
    /<iframe/gi,
    /<object/gi,
    /<embed/gi,
    /<link/gi,
    /<meta/gi,
    /<style/gi,
    /<form/gi,
    /<input/gi,
    /<textarea/gi,
    /<select/gi,
    /<button/gi,
    /<a\s+href\s*=\s*["']?javascript:/gi,
    /<img\s+src\s*=\s*["']?javascript:/gi,
  ]

  public validate(input: string, type: 'text' | 'email' | 'number' | 'ticker'): boolean {
    if (!input || typeof input !== 'string') {
      return false
    }

    // Check for suspicious patterns first
    if (this.containsSuspiciousPatterns(input)) {
      return false
    }

    // Check length
    if (input.length > this.maxLengths[type]) {
      return false
    }

    // Type-specific validation
    switch (type) {
      case 'email':
        return this.patterns.email.test(input.trim())
      
      case 'ticker':
        return this.patterns.ticker.test(input.trim())
      
      case 'number':
        return this.patterns.number.test(input.trim())
      
      case 'text':
        return this.patterns.text.test(input.trim())
      
      default:
        return false
    }
  }

  public sanitize(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    // Remove suspicious patterns
    let sanitized = input
    this.suspiciousPatterns.forEach(pattern => {
      sanitized = sanitized.replace(pattern, '')
    })

    // Remove HTML tags
    sanitized = sanitized.replace(/<[^>]*>/g, '')

    // Remove null bytes and control characters
    sanitized = sanitized.replace(/[\x00-\x1F\x7F]/g, '')

    // Remove multiple spaces
    sanitized = sanitized.replace(/\s+/g, ' ')

    // Trim whitespace
    sanitized = sanitized.trim()

    return sanitized
  }

  public validateAndSanitize(input: string, type: 'text' | 'email' | 'number' | 'ticker'): { isValid: boolean; sanitized: string } {
    const sanitized = this.sanitize(input)
    const isValid = this.validate(sanitized, type)
    
    return {
      isValid,
      sanitized: isValid ? sanitized : '',
    }
  }

  private containsSuspiciousPatterns(input: string): boolean {
    return this.suspiciousPatterns.some(pattern => pattern.test(input))
  }

  // Specialized validation for trading-specific inputs
  public validateTickerSymbol(ticker: string): boolean {
    if (!this.validate(ticker, 'ticker')) {
      return false
    }

    // Additional trading-specific validation
    const allowedTickers = [
      'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
      'VOO', 'SPY', 'QQQ', 'IWM', 'GLD', 'SLV', 'TLT', 'VTI'
    ]

    return allowedTickers.includes(ticker.toUpperCase())
  }

  public validateAmount(amount: string): boolean {
    if (!this.validate(amount, 'number')) {
      return false
    }

    const num = parseFloat(amount)
    return !isNaN(num) && num >= 0 && num <= 1000000 // Max $1M
  }

  public validatePercentage(percentage: string): boolean {
    if (!this.validate(percentage, 'number')) {
      return false
    }

    const num = parseFloat(percentage)
    return !isNaN(num) && num >= 0 && num <= 100
  }

  // Rate limiting for input validation
  private validationAttempts = new Map<string, { count: number; lastAttempt: number }>()
  private readonly maxAttempts = 10
  private readonly timeWindow = 60000 // 1 minute

  public validateWithRateLimit(input: string, type: 'text' | 'email' | 'number' | 'ticker', identifier: string): boolean {
    const now = Date.now()
    const attempts = this.validationAttempts.get(identifier) || { count: 0, lastAttempt: 0 }

    // Reset if time window has passed
    if (now - attempts.lastAttempt > this.timeWindow) {
      attempts.count = 0
    }

    // Check rate limit
    if (attempts.count >= this.maxAttempts) {
      return false
    }

    // Update attempts
    attempts.count++
    attempts.lastAttempt = now
    this.validationAttempts.set(identifier, attempts)

    // Perform validation
    return this.validate(input, type)
  }

  // Clean up old rate limiting data
  public cleanupRateLimitData(): void {
    const now = Date.now()
    Array.from(this.validationAttempts.entries()).forEach(([identifier, attempts]) => {
      if (now - attempts.lastAttempt > this.timeWindow) {
        this.validationAttempts.delete(identifier)
      }
    })
  }
} 