export class XSSProtection {
  private readonly xssPatterns = [
    // Script tags and event handlers
    /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi,
    /<script[^>]*>/gi,
    /javascript:/gi,
    /vbscript:/gi,
    /on\w+\s*=/gi,
    /onload\s*=/gi,
    /onerror\s*=/gi,
    /onclick\s*=/gi,
    /onmouseover\s*=/gi,
    /onfocus\s*=/gi,
    /onblur\s*=/gi,
    /onchange\s*=/gi,
    /onsubmit\s*=/gi,
    /onreset\s*=/gi,
    /onselect\s*=/gi,
    /onunload\s*=/gi,
    
    // Data URIs
    /data:text\/html/gi,
    /data:application\/javascript/gi,
    /data:application\/x-javascript/gi,
    /data:application\/ecmascript/gi,
    /data:application\/x-ecmascript/gi,
    
    // Dangerous HTML elements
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
    
    // Dangerous attributes
    /<[^>]*\s+href\s*=\s*["']?javascript:/gi,
    /<[^>]*\s+src\s*=\s*["']?javascript:/gi,
    /<[^>]*\s+action\s*=\s*["']?javascript:/gi,
    /<[^>]*\s+formaction\s*=\s*["']?javascript:/gi,
    /<[^>]*\s+on\w+\s*=/gi,
    
    // CSS expressions
    /expression\s*\(/gi,
    /url\s*\(\s*["']?javascript:/gi,
    
    // Unicode and encoding bypasses
    /&#x?[0-9a-f]+/gi,
    /\\u[0-9a-f]{4}/gi,
    /\\x[0-9a-f]{2}/gi,
    
    // Null bytes and control characters
    /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g,
    
    // SQL injection patterns
    /(\b(union|select|insert|update|delete|drop|create|alter|exec|execute|script|eval|expression)\b)/gi,
    
    // Command injection patterns
    /(\b(cmd|command|exec|system|shell|bash|sh|powershell|wscript|cscript)\b)/gi,
  ]

  private readonly dangerousFunctions = [
    'eval',
    'Function',
    'setTimeout',
    'setInterval',
    'execScript',
    'document.write',
    'document.writeln',
    'innerHTML',
    'outerHTML',
    'insertAdjacentHTML',
  ]

  public detect(input: string): boolean {
    if (!input || typeof input !== 'string') {
      return false
    }

    // Check for XSS patterns
    if (this.containsXSSPatterns(input)) {
      return true
    }

    // Check for dangerous function calls
    if (this.containsDangerousFunctions(input)) {
      return true
    }

    // Check for encoded payloads
    if (this.containsEncodedPayloads(input)) {
      return true
    }

    return false
  }

  public sanitize(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    let sanitized = input

    // Remove XSS patterns
    this.xssPatterns.forEach(pattern => {
      sanitized = sanitized.replace(pattern, '')
    })

    // Remove HTML tags
    sanitized = sanitized.replace(/<[^>]*>/g, '')

    // Remove null bytes and control characters
    sanitized = sanitized.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, '')

    // Decode common encodings
    sanitized = this.decodeCommonEncodings(sanitized)

    // Remove multiple spaces
    sanitized = sanitized.replace(/\s+/g, ' ')

    // Trim whitespace
    sanitized = sanitized.trim()

    return sanitized
  }

  public validateAndSanitize(input: string): { isSafe: boolean; sanitized: string } {
    const isSafe = !this.detect(input)
    const sanitized = this.sanitize(input)
    
    return {
      isSafe,
      sanitized,
    }
  }

  private containsXSSPatterns(input: string): boolean {
    return this.xssPatterns.some(pattern => pattern.test(input))
  }

  private containsDangerousFunctions(input: string): boolean {
    return this.dangerousFunctions.some(func => 
      new RegExp(`\\b${func}\\s*\\(`, 'gi').test(input)
    )
  }

  private containsEncodedPayloads(input: string): boolean {
    // Check for URL encoding
    if (/%[0-9a-fA-F]{2}/.test(input)) {
      try {
        const decoded = decodeURIComponent(input)
        if (this.containsXSSPatterns(decoded)) {
          return true
        }
      } catch {
        // Invalid URL encoding
      }
    }

    // Check for HTML entities
    if (/&#[0-9]+;|&#x[0-9a-fA-F]+;/.test(input)) {
      const decoded = input
        .replace(/&#(\d+);/g, (_, code) => String.fromCharCode(parseInt(code)))
        .replace(/&#x([0-9a-fA-F]+);/g, (_, code) => String.fromCharCode(parseInt(code, 16)))
      
      if (this.containsXSSPatterns(decoded)) {
        return true
      }
    }

    // Check for Unicode escapes
    if (/\\u[0-9a-fA-F]{4}/.test(input)) {
      const decoded = input.replace(/\\u([0-9a-fA-F]{4})/g, (_, code) => 
        String.fromCharCode(parseInt(code, 16))
      )
      
      if (this.containsXSSPatterns(decoded)) {
        return true
      }
    }

    return false
  }

  private decodeCommonEncodings(input: string): string {
    let decoded = input

    // Decode URL encoding
    try {
      decoded = decodeURIComponent(decoded)
    } catch {
      // Invalid URL encoding, keep as is
    }

    // Decode HTML entities
    decoded = decoded
      .replace(/&amp;/g, '&')
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"')
      .replace(/&#39;/g, "'")
      .replace(/&#(\d+);/g, (_, code) => String.fromCharCode(parseInt(code)))
      .replace(/&#x([0-9a-fA-F]+);/g, (_, code) => String.fromCharCode(parseInt(code, 16)))

    // Decode Unicode escapes
    decoded = decoded.replace(/\\u([0-9a-fA-F]{4})/g, (_, code) => 
      String.fromCharCode(parseInt(code, 16))
    )

    return decoded
  }

  // Specialized methods for different contexts
  public sanitizeForHTML(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    return input
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;')
  }

  public sanitizeForAttribute(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    return input
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
  }

  public sanitizeForURL(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    // Only allow safe URL characters
    return input.replace(/[^a-zA-Z0-9\-._~:/?#[\]@!$&'()*+,;=%]/g, '')
  }

  public sanitizeForCSS(input: string): string {
    if (!input || typeof input !== 'string') {
      return ''
    }

    // Remove dangerous CSS patterns
    return input
      .replace(/expression\s*\(/gi, '')
      .replace(/url\s*\(\s*["']?javascript:/gi, '')
      .replace(/<script/gi, '')
      .replace(/javascript:/gi, '')
  }

  // Rate limiting for XSS detection
  private detectionAttempts = new Map<string, { count: number; lastAttempt: number }>()
  private readonly maxDetectionAttempts = 5
  private readonly detectionTimeWindow = 30000 // 30 seconds

  public detectWithRateLimit(input: string, identifier: string): boolean {
    const now = Date.now()
    const attempts = this.detectionAttempts.get(identifier) || { count: 0, lastAttempt: 0 }

    // Reset if time window has passed
    if (now - attempts.lastAttempt > this.detectionTimeWindow) {
      attempts.count = 0
    }

    // Check rate limit
    if (attempts.count >= this.maxDetectionAttempts) {
      return true // Assume malicious if rate limited
    }

    // Update attempts
    attempts.count++
    attempts.lastAttempt = now
    this.detectionAttempts.set(identifier, attempts)

    // Perform detection
    return this.detect(input)
  }

  // Clean up old rate limiting data
  public cleanupRateLimitData(): void {
    const now = Date.now()
    Array.from(this.detectionAttempts.entries()).forEach(([identifier, attempts]) => {
      if (now - attempts.lastAttempt > this.detectionTimeWindow) {
        this.detectionAttempts.delete(identifier)
      }
    })
  }
} 