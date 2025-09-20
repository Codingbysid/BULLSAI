'use client'

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { SecurityUtils } from './SecurityUtils'
import { InputValidator } from './InputValidator'
import { XSSProtection } from './XSSProtection'

interface SecurityContextType {
  validateInput: (input: string, type: 'text' | 'email' | 'number' | 'ticker') => boolean
  sanitizeInput: (input: string) => string
  detectXSS: (input: string) => boolean
  logSecurityEvent: (event: string, details?: any) => void
  isSecure: boolean
}

const SecurityContext = createContext<SecurityContextType | undefined>(undefined)

export const useSecurity = () => {
  const context = useContext(SecurityContext)
  if (!context) {
    throw new Error('useSecurity must be used within a SecurityProvider')
  }
  return context
}

interface SecurityProviderProps {
  children: ReactNode
}

export const SecurityProvider: React.FC<SecurityProviderProps> = ({ children }) => {
  const [isSecure, setIsSecure] = useState(true)
  const [securityUtils] = useState(() => new SecurityUtils())
  const [inputValidator] = useState(() => new InputValidator())
  const [xssProtection] = useState(() => new XSSProtection())

  useEffect(() => {
    // Security checks on mount
    const performSecurityChecks = () => {
      // Check if running in secure context (HTTPS)
      if (typeof window !== 'undefined') {
        const isSecureContext = window.isSecureContext
        setIsSecure(isSecureContext)
        
        if (!isSecureContext) {
          console.warn('Application is not running in a secure context')
        }
      }

      // Check for common security vulnerabilities
      securityUtils.checkForVulnerabilities()
    }

    performSecurityChecks()
  }, [securityUtils])

  const validateInput = (input: string, type: 'text' | 'email' | 'number' | 'ticker'): boolean => {
    return inputValidator.validate(input, type)
  }

  const sanitizeInput = (input: string): string => {
    return inputValidator.sanitize(input)
  }

  const detectXSS = (input: string): boolean => {
    return xssProtection.detect(input)
  }

  const logSecurityEvent = (event: string, details?: any) => {
    securityUtils.logEvent(event, details)
  }

  const contextValue: SecurityContextType = {
    validateInput,
    sanitizeInput,
    detectXSS,
    logSecurityEvent,
    isSecure,
  }

  return (
    <SecurityContext.Provider value={contextValue}>
      {children}
    </SecurityContext.Provider>
  )
} 