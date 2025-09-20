'use client'

import React, { useState, useCallback, ReactNode, FormEvent } from 'react'
import { useSecurity } from './SecurityProvider'

interface SecureFormProps {
  onSubmit: (data: any) => void | Promise<void>
  children: ReactNode
  className?: string
  id?: string
}

interface FormData {
  [key: string]: string | number | boolean
}

export const SecureForm: React.FC<SecureFormProps> = ({
  onSubmit,
  children,
  className = '',
  id,
}) => {
  const { validateInput, sanitizeInput, detectXSS, logSecurityEvent } = useSecurity()
  const [formData, setFormData] = useState<FormData>({})
  const [errors, setErrors] = useState<{ [key: string]: string }>({})
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleInputChange = useCallback((name: string, value: string, type: 'text' | 'email' | 'number' | 'ticker' = 'text') => {
    // Security checks
    if (detectXSS(value)) {
      logSecurityEvent('xss_attempt_detected', { field: name, value: value.substring(0, 100) })
      setErrors(prev => ({ ...prev, [name]: 'Invalid input detected' }))
      return
    }

    // Validate input
    if (!validateInput(value, type)) {
      setErrors(prev => ({ ...prev, [name]: `Invalid ${type} format` }))
      return
    }

    // Sanitize input
    const sanitizedValue = sanitizeInput(value)

    // Clear error for this field
    setErrors(prev => {
      const newErrors = { ...prev }
      delete newErrors[name]
      return newErrors
    })

    // Update form data
    setFormData(prev => ({ ...prev, [name]: sanitizedValue }))
  }, [validateInput, sanitizeInput, detectXSS, logSecurityEvent])

  const handleSubmit = useCallback(async (e: FormEvent) => {
    e.preventDefault()
    
    if (isSubmitting) {
      return
    }

    // Check for any remaining errors
    if (Object.keys(errors).length > 0) {
      logSecurityEvent('form_submission_with_errors', { errors })
      return
    }

    setIsSubmitting(true)

    try {
      // Log form submission
      logSecurityEvent('secure_form_submission', { 
        formId: id,
        fieldCount: Object.keys(formData).length 
      })

      await onSubmit(formData)
    } catch (error) {
      logSecurityEvent('form_submission_error', { 
        formId: id,
        error: error instanceof Error ? error.message : 'Unknown error'
      })
      console.error('Form submission error:', error)
    } finally {
      setIsSubmitting(false)
    }
  }, [formData, errors, isSubmitting, onSubmit, id, logSecurityEvent])

  return (
    <form 
      onSubmit={handleSubmit}
      className={className}
      id={id}
      noValidate
    >
      {React.Children.map(children, (child) => {
        if (React.isValidElement(child) && child.props.name) {
          return React.cloneElement(child as React.ReactElement<any>, {
            onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
              const { name, value, type } = e.target
              const inputType = type === 'email' ? 'email' : 
                              type === 'number' ? 'number' : 
                              name.includes('ticker') ? 'ticker' : 'text'
              
              handleInputChange(name, value, inputType)
              
              // Call original onChange if it exists
              if (child.props.onChange) {
                child.props.onChange(e)
              }
            },
            value: formData[child.props.name] || '',
            error: errors[child.props.name],
            disabled: isSubmitting,
          })
        }
        return child
      })}
    </form>
  )
}

// Secure Input Component
interface SecureInputProps {
  name: string
  type?: 'text' | 'email' | 'number' | 'password'
  placeholder?: string
  required?: boolean
  className?: string
  error?: string
  disabled?: boolean
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void
  value?: string
}

export const SecureInput: React.FC<SecureInputProps> = ({
  name,
  type = 'text',
  placeholder,
  required = false,
  className = '',
  error,
  disabled = false,
  onChange,
  value = '',
}) => {
  return (
    <div className="mb-4">
      <input
        type={type}
        name={name}
        placeholder={placeholder}
        required={required}
        className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${
          error ? 'border-red-500' : 'border-gray-300'
        } ${disabled ? 'bg-gray-100 cursor-not-allowed' : ''} ${className}`}
        disabled={disabled}
        onChange={onChange}
        value={value}
        autoComplete="off"
        spellCheck="false"
      />
      {error && (
        <p className="mt-1 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}

// Secure TextArea Component
interface SecureTextAreaProps {
  name: string
  placeholder?: string
  required?: boolean
  className?: string
  rows?: number
  error?: string
  disabled?: boolean
  onChange?: (e: React.ChangeEvent<HTMLTextAreaElement>) => void
  value?: string
}

export const SecureTextArea: React.FC<SecureTextAreaProps> = ({
  name,
  placeholder,
  required = false,
  className = '',
  rows = 3,
  error,
  disabled = false,
  onChange,
  value = '',
}) => {
  return (
    <div className="mb-4">
      <textarea
        name={name}
        placeholder={placeholder}
        required={required}
        rows={rows}
        className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${
          error ? 'border-red-500' : 'border-gray-300'
        } ${disabled ? 'bg-gray-100 cursor-not-allowed' : ''} ${className}`}
        disabled={disabled}
        onChange={onChange}
        value={value}
        autoComplete="off"
        spellCheck="false"
      />
      {error && (
        <p className="mt-1 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}

// Secure Select Component
interface SecureSelectProps {
  name: string
  options: Array<{ value: string; label: string }>
  placeholder?: string
  required?: boolean
  className?: string
  error?: string
  disabled?: boolean
  onChange?: (e: React.ChangeEvent<HTMLSelectElement>) => void
  value?: string
}

export const SecureSelect: React.FC<SecureSelectProps> = ({
  name,
  options,
  placeholder,
  required = false,
  className = '',
  error,
  disabled = false,
  onChange,
  value = '',
}) => {
  return (
    <div className="mb-4">
      <select
        name={name}
        required={required}
        className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${
          error ? 'border-red-500' : 'border-gray-300'
        } ${disabled ? 'bg-gray-100 cursor-not-allowed' : ''} ${className}`}
        disabled={disabled}
        onChange={onChange}
        value={value}
      >
        {placeholder && (
          <option value="" disabled>
            {placeholder}
          </option>
        )}
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      {error && (
        <p className="mt-1 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}

// Secure Button Component
interface SecureButtonProps {
  type?: 'submit' | 'button' | 'reset'
  children: ReactNode
  className?: string
  disabled?: boolean
  onClick?: () => void
}

export const SecureButton: React.FC<SecureButtonProps> = ({
  type = 'button',
  children,
  className = '',
  disabled = false,
  onClick,
}) => {
  return (
    <button
      type={type}
      className={`px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-400 disabled:cursor-not-allowed ${className}`}
      disabled={disabled}
      onClick={onClick}
    >
      {children}
    </button>
  )
} 