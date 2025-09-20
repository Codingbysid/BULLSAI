'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { 
  ArrowUpIcon, 
  ArrowDownIcon, 
  ChartBarIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  PlusIcon
} from '@heroicons/react/24/outline'
import { apiClient, SupportedTickersResponse, SupportedTickerAnalysis } from '@/utils/api'

interface TradeRecord {
  ticker: string
  action: 'buy' | 'sell'
  quantity: number
  price: number
  timestamp: string
  user_notes?: string
}

export default function SupportedTickersAnalysis() {
  const [analysisData, setAnalysisData] = useState<SupportedTickersResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  
  // Trade recording state
  const [showTradeForm, setShowTradeForm] = useState(false)
  const [selectedTicker, setSelectedTicker] = useState('')
  const [tradeForm, setTradeForm] = useState<TradeRecord>({
    ticker: '',
    action: 'buy',
    quantity: 0,
    price: 0,
    timestamp: new Date().toISOString(),
    user_notes: ''
  })

  const supportedTickers = ['NVDA', 'AAPL', 'MSFT', 'GOOGL', 'AMZN']

  useEffect(() => {
    loadAnalysis()
    // Set up auto-refresh every 5 minutes
    const interval = setInterval(loadAnalysis, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [])

  const loadAnalysis = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await apiClient.getSupportedTickersAnalysis()
      setAnalysisData(data)
      setLastUpdated(new Date())
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load analysis')
    } finally {
      setLoading(false)
    }
  }

  const recordTrade = async () => {
    try {
      const response = await fetch('http://localhost:5001/api/trade/record', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...tradeForm,
          timestamp: new Date().toISOString()
        })
      })

      if (response.ok) {
        const result = await response.json()
        setShowTradeForm(false)
        setTradeForm({
          ticker: '',
          action: 'buy',
          quantity: 0,
          price: 0,
          timestamp: new Date().toISOString(),
          user_notes: ''
        })
        alert(`Trade recorded successfully: ${tradeForm.action.toUpperCase()} ${tradeForm.quantity} shares of ${tradeForm.ticker}`)
      } else {
        const error = await response.json()
        alert(`Failed to record trade: ${error.error}`)
      }
    } catch (err) {
      alert('Failed to record trade. Please try again.')
      console.error('Trade recording error:', err)
    }
  }

  const fillTradeFromRecommendation = (ticker: string, analysis: SupportedTickerAnalysis) => {
    if (analysis.recommendation === 'HOLD') return
    
    setSelectedTicker(ticker)
    setTradeForm({
      ticker: ticker,
      action: analysis.recommendation.toLowerCase() as 'buy' | 'sell',
      quantity: analysis.recommendation === 'BUY' ? 10 : 0, // Default to 10 shares for buy
      price: analysis.current_price, // Use current price as default
      timestamp: new Date().toISOString(),
      user_notes: `Based on AI recommendation: ${analysis.reasoning.substring(0, 100)}...`
    })
    setShowTradeForm(true)
  }

  const getRecommendationColor = (recommendation: string) => {
    switch (recommendation) {
      case 'BUY':
        return 'bg-green-100 text-green-800 border-green-200'
      case 'SELL':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'HOLD':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const getRecommendationIcon = (recommendation: string) => {
    switch (recommendation) {
      case 'BUY':
        return <ArrowUpIcon className="h-4 w-4 text-green-600" />
      case 'SELL':
        return <ArrowDownIcon className="h-4 w-4 text-red-600" />
      case 'HOLD':
        return <ChartBarIcon className="h-4 w-4 text-yellow-600" />
      default:
        return <ChartBarIcon className="h-4 w-4 text-gray-600" />
    }
  }

  const getRiskLevelColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'low':
        return 'bg-green-100 text-green-800'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800'
      case 'high':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (loading && !analysisData) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <ExclamationTriangleIcon className="h-12 w-12 text-red-500 mx-auto mb-4" />
          <div className="text-lg text-red-600 mb-4">Error: {error}</div>
          <Button onClick={loadAnalysis}>Retry</Button>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header with refresh button and last updated */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-gray-900">95% Accuracy Model Analysis</h2>
          <p className="text-gray-600">Real-time recommendations for supported tickers</p>
        </div>
        <div className="flex items-center space-x-4">
          {lastUpdated && (
            <div className="flex items-center text-sm text-gray-500">
              <ClockIcon className="h-4 w-4 mr-1" />
              Last updated: {lastUpdated.toLocaleTimeString()}
            </div>
          )}
          <Button onClick={loadAnalysis} disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </Button>
        </div>
      </div>

      {/* Model Status */}
      {analysisData?.model_info && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <CheckCircleIcon className="h-5 w-5 text-green-600 mr-2" />
              Model Status
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {(analysisData.model_info.target_accuracy * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Target Accuracy</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {analysisData.model_info.models_loaded}
                </div>
                <div className="text-sm text-gray-600">Models Loaded</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">
                  {analysisData.model_info.kaggle_ensemble_available ? 'Active' : 'Inactive'}
                </div>
                <div className="text-sm text-gray-600">Kaggle Ensemble</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Ticker Analysis Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {supportedTickers.map((ticker) => {
          const analysis = analysisData?.data[ticker]
          
          if (!analysis) {
            return (
              <Card key={ticker} className="border-red-200">
                <CardHeader>
                  <CardTitle className="text-red-600">{ticker}</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-red-600">Analysis unavailable</div>
                </CardContent>
              </Card>
            )
          }

          return (
            <Card key={ticker} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div>
                    <CardTitle className="text-lg">{ticker}</CardTitle>
                    <div className="text-sm text-gray-600">
                      ${analysis.current_price.toFixed(2)}
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {getRecommendationIcon(analysis.recommendation)}
                    <Badge className={getRecommendationColor(analysis.recommendation)}>
                      {analysis.recommendation}
                    </Badge>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Price Change */}
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Price Change</span>
                  <div className={`text-sm font-semibold ${
                    analysis.price_change >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {analysis.price_change >= 0 ? '+' : ''}{analysis.price_change.toFixed(2)} 
                    ({analysis.price_change_percent})
                  </div>
                </div>

                {/* Confidence */}
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Confidence</span>
                  <div className="text-sm font-semibold text-blue-600">
                    {(analysis.confidence * 100).toFixed(1)}%
                  </div>
                </div>

                {/* Risk Level */}
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Risk Level</span>
                  <Badge className={getRiskLevelColor(analysis.risk_level)}>
                    {analysis.risk_level.toUpperCase()}
                  </Badge>
                </div>

                {/* Ensemble Agreement */}
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">Model Agreement</span>
                  <div className="text-sm font-semibold text-purple-600">
                    {(analysis.ensemble_agreement * 100).toFixed(0)}%
                  </div>
                </div>

                {/* Reasoning */}
                <div className="pt-2 border-t">
                  <div className="text-sm text-gray-600 mb-1">Analysis</div>
                  <div className="text-sm text-gray-800 line-clamp-3">
                    {analysis.reasoning}
                  </div>
                </div>

                {/* Models Used */}
                {analysis.models_used.length > 0 && (
                  <div className="pt-2 border-t">
                    <div className="text-sm text-gray-600 mb-1">Models Used</div>
                    <div className="flex flex-wrap gap-1">
                      {analysis.models_used.map((model) => (
                        <Badge key={model} className="text-xs border border-gray-300 bg-gray-50">
                          {model}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Record Trade Button */}
                {analysis.recommendation !== 'HOLD' && (
                  <div className="pt-4 border-t">
                    <Button 
                      onClick={() => fillTradeFromRecommendation(ticker, analysis)}
                      className="w-full bg-blue-600 hover:bg-blue-700 text-white"
                    >
                      <PlusIcon className="h-4 w-4 mr-2" />
                      Record Trade
                    </Button>
                  </div>
                )}

                {/* Error Display */}
                {analysis.error && (
                  <div className="pt-2 border-t">
                    <div className="text-sm text-red-600">
                      Error: {analysis.error}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Trade Recording Modal */}
      {showTradeForm && (
        <Card className="border-blue-200">
          <CardHeader>
            <CardTitle>Record Trade for {selectedTicker}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-700">Ticker</label>
                <Input
                  value={tradeForm.ticker}
                  onChange={(e) => setTradeForm({...tradeForm, ticker: e.target.value.toUpperCase()})}
                  placeholder="Ticker"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Action</label>
                <select
                  value={tradeForm.action}
                  onChange={(e) => setTradeForm({...tradeForm, action: e.target.value as 'buy' | 'sell'})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="buy">Buy</option>
                  <option value="sell">Sell</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-700">Quantity</label>
                <input
                  type="number"
                  value={tradeForm.quantity.toString()}
                  onChange={(e) => setTradeForm({...tradeForm, quantity: parseInt(e.target.value) || 0})}
                  placeholder="Number of shares"
                  className="flex h-10 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm ring-offset-white file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-gray-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-gray-950 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Price per Share</label>
                <input
                  type="number"
                  step="0.01"
                  value={tradeForm.price.toString()}
                  onChange={(e) => setTradeForm({...tradeForm, price: parseFloat(e.target.value) || 0})}
                  placeholder="Execution price"
                  className="flex h-10 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm ring-offset-white file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-gray-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-gray-950 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                />
              </div>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-700">Notes</label>
              <Input
                value={tradeForm.user_notes || ''}
                onChange={(e) => setTradeForm({...tradeForm, user_notes: e.target.value})}
                placeholder="Optional notes about this trade"
              />
            </div>
            <div className="flex space-x-2">
              <Button onClick={recordTrade} className="flex-1 bg-green-600 hover:bg-green-700">
                Record Trade
              </Button>
              <Button 
                onClick={() => setShowTradeForm(false)} 
                variant="outline" 
                className="flex-1"
              >
                Cancel
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Summary Statistics */}
      {analysisData?.data && (
        <Card>
          <CardHeader>
            <CardTitle>Summary Statistics</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {Object.values(analysisData.data).filter(a => a.recommendation === 'BUY').length}
                </div>
                <div className="text-sm text-gray-600">Buy Recommendations</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-red-600">
                  {Object.values(analysisData.data).filter(a => a.recommendation === 'SELL').length}
                </div>
                <div className="text-sm text-gray-600">Sell Recommendations</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-yellow-600">
                  {Object.values(analysisData.data).filter(a => a.recommendation === 'HOLD').length}
                </div>
                <div className="text-sm text-gray-600">Hold Recommendations</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">
                  {(Object.values(analysisData.data).reduce((sum, a) => sum + a.confidence, 0) / Object.values(analysisData.data).length * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Average Confidence</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
} 