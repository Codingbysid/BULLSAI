'use client'

import { useState, useEffect } from 'react'
import { CheckCircleIcon, ExclamationTriangleIcon, InformationCircleIcon } from '@heroicons/react/24/outline'

interface ModelStatus {
  success: boolean
  breakthrough_status: boolean
  fallback_mode: boolean
  model_type: string
  models_loaded: string[]
  accuracy: number
  features_count: number
  last_loaded: string
  error?: string
}

interface ModelStatusBannerProps {
  className?: string
  showDetails?: boolean
}

export default function ModelStatusBanner({ className = '', showDetails = false }: ModelStatusBannerProps) {
  const [modelStatus, setModelStatus] = useState<ModelStatus | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [showDetailsState, setShowDetailsState] = useState(showDetails)

  useEffect(() => {
    fetchModelStatus()
    // Refresh status every 30 seconds
    const interval = setInterval(fetchModelStatus, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchModelStatus = async () => {
    try {
      setIsLoading(true)
      const response = await fetch('http://localhost:5001/api/model/status')
      if (response.ok) {
        const data = await response.json()
        setModelStatus(data)
      } else {
        setModelStatus({
          success: false,
          breakthrough_status: false,
          fallback_mode: true,
          model_type: 'Unknown',
          models_loaded: [],
          accuracy: 0,
          features_count: 0,
          last_loaded: new Date().toISOString(),
          error: 'Failed to fetch model status'
        })
      }
    } catch (error) {
      setModelStatus({
        success: false,
        breakthrough_status: false,
        fallback_mode: true,
        model_type: 'Unknown',
        models_loaded: [],
        accuracy: 0,
        features_count: 0,
        last_loaded: new Date().toISOString(),
        error: 'Network error'
      })
    } finally {
      setIsLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className={`bg-gray-50 border border-gray-200 rounded-lg p-3 ${className}`}>
        <div className="flex items-center space-x-2">
          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
          <span className="text-sm text-gray-600">Checking model status...</span>
        </div>
      </div>
    )
  }

  if (!modelStatus) {
    return null
  }

  const isActive = modelStatus.success && modelStatus.breakthrough_status && !modelStatus.fallback_mode
  const isWarning = modelStatus.success && (modelStatus.fallback_mode || !modelStatus.breakthrough_status)
  const isError = !modelStatus.success

  const bannerClass = isActive 
    ? 'bg-green-50 border-green-200 text-green-800' 
    : isWarning 
    ? 'bg-yellow-50 border-yellow-200 text-yellow-800'
    : 'bg-red-50 border-red-200 text-red-800'

  const iconClass = isActive 
    ? 'text-green-500' 
    : isWarning 
    ? 'text-yellow-500'
    : 'text-red-500'

  const Icon = isActive 
    ? CheckCircleIcon 
    : isWarning 
    ? ExclamationTriangleIcon
    : ExclamationTriangleIcon

  return (
    <div className={`border rounded-lg p-3 ${bannerClass} ${className}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Icon className={`h-5 w-5 ${iconClass}`} />
          <div>
            <span className="text-sm font-medium">
              {isActive 
                ? '✅ 95% Accuracy Model Active' 
                : isWarning 
                ? '⚠️ Model Running (Fallback Mode)' 
                : '❌ Model Error'}
            </span>
            {modelStatus.error && (
              <p className="text-xs mt-1 opacity-75">{modelStatus.error}</p>
            )}
          </div>
        </div>
        
        <button
          onClick={() => setShowDetailsState(!showDetailsState)}
          className="text-xs underline hover:no-underline opacity-75"
        >
          {showDetailsState ? 'Hide Details' : 'Show Details'}
        </button>
      </div>

      {showDetailsState && (
        <div className="mt-3 pt-3 border-t border-current border-opacity-20">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
            <div>
              <span className="font-medium">Model Type:</span> {modelStatus.model_type}
            </div>
            <div>
              <span className="font-medium">Accuracy:</span> {(modelStatus.accuracy * 100).toFixed(1)}%
            </div>
            <div>
              <span className="font-medium">Features:</span> {modelStatus.features_count}
            </div>
            <div>
              <span className="font-medium">Last Loaded:</span> {new Date(modelStatus.last_loaded).toLocaleString()}
            </div>
            <div className="md:col-span-2">
              <span className="font-medium">Models Loaded:</span>
              <div className="mt-1 flex flex-wrap gap-1">
                {modelStatus.models_loaded.map((model, index) => (
                  <span 
                    key={index}
                    className="px-2 py-1 bg-current bg-opacity-10 rounded text-xs"
                  >
                    {model}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
} 