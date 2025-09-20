'use client'

import { useState, useEffect } from 'react'
import { 
  ChartBarIcon, 
  ArrowTrendingUpIcon, 
  ArrowTrendingDownIcon,
  ArrowUpIcon,
  ArrowDownIcon,
  ArrowPathIcon,
  XMarkIcon,
  PlusIcon,
  ChartBarSquareIcon
} from '@heroicons/react/24/outline'

interface PortfolioData {
  total_value: number
  cash: number
  invested: number
  profit_loss: number
  position_count: number
  positions: Array<{
    ticker: string
    shares: number
    avg_price: number
    current_price: number
    value: number
    profit_loss: number
  }>
}

interface AnalysisResult {
  recommendations: {
    top_buys: Array<{
      ticker: string
      current_price: number
      recommendation: string
      personalized_score: number
    }>
    top_sells: Array<{
      ticker: string
      current_price: number
      recommendation: string
      personalized_score: number
    }>
    risk_analysis: {
      diversification_score: number
      recommended_positions: number
      risk_level: string
    }
  }
}

export default function PortfolioAnalysisPage() {
  const [portfolioData, setPortfolioData] = useState<PortfolioData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  
  // Modal states
  const [showAddPositionModal, setShowAddPositionModal] = useState(false)
  const [showAnalysisModal, setShowAnalysisModal] = useState(false)
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null)
  const [isAnalysisLoading, setIsAnalysisLoading] = useState(false)
  
  // Add position form state
  const [newPosition, setNewPosition] = useState({
    ticker: '',
    shares: '',
    price: ''
  })
  const [isAddingPosition, setIsAddingPosition] = useState(false)

  useEffect(() => {
    fetchPortfolioData()
  }, [])

  const fetchPortfolioData = async () => {
    try {
      setIsLoading(true)
      setError('')
      const response = await fetch('http://localhost:5001/api/portfolio')
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      const data = await response.json()
      setPortfolioData(data)
    } catch (err) {
      console.error('Error fetching portfolio data:', err)
      setError('Failed to load portfolio data. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddPosition = async (e: React.FormEvent) => {
    e.preventDefault()
    
    // Validation
    if (!newPosition.ticker || !newPosition.shares || !newPosition.price) {
      setError('Please fill in all fields')
      return
    }
    
    const ticker = newPosition.ticker.toUpperCase()
    const shares = parseFloat(newPosition.shares)
    const price = parseFloat(newPosition.price)
    
    if (isNaN(shares) || shares <= 0) {
      setError('Please enter a valid number of shares')
      return
    }
    
    if (isNaN(price) || price <= 0) {
      setError('Please enter a valid price')
      return
    }
    
    try {
      setIsAddingPosition(true)
      setError('')
      
      const response = await fetch('http://localhost:5001/api/trade/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ticker: ticker,
          shares: shares,
          price: price,
          action: 'buy'
        })
      })
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const result = await response.json()
      
      if (result.success) {
        // Reset form and close modal
        setNewPosition({ ticker: '', shares: '', price: '' })
        setShowAddPositionModal(false)
        // Refresh portfolio data
        await fetchPortfolioData()
      } else {
        setError(result.error || 'Failed to add position')
      }
    } catch (err) {
      console.error('Error adding position:', err)
      setError('Failed to add position. Please try again.')
    } finally {
      setIsAddingPosition(false)
    }
  }

  const handleRunAnalysis = async () => {
    try {
      setIsAnalysisLoading(true)
      setError('')
      
      const response = await fetch('http://localhost:5001/api/analysis')
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const data = await response.json()
      setAnalysisResult(data)
      setShowAnalysisModal(true)
    } catch (err) {
      console.error('Error running analysis:', err)
      setError('Failed to run analysis. Please try again.')
    } finally {
      setIsAnalysisLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex">
            <div className="flex-shrink-0">
              <XMarkIcon className="h-5 w-5 text-red-400" />
            </div>
            <div className="ml-3">
              <p className="text-sm text-red-800">{error}</p>
            </div>
            <div className="ml-auto pl-3">
              <button
                onClick={() => setError('')}
                className="inline-flex text-red-400 hover:text-red-600"
              >
                <XMarkIcon className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Portfolio Analysis</h1>
          <p className="text-gray-600">Detailed analysis of your investment portfolio</p>
        </div>
        <button
          onClick={fetchPortfolioData}
          className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          <ArrowPathIcon className="w-4 h-4" />
          <span>Refresh</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Portfolio Summary</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Total Value:</span>
              <span className="font-semibold">${portfolioData?.total_value?.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Invested:</span>
              <span className="font-semibold">${portfolioData?.invested?.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Cash:</span>
              <span className="font-semibold">${portfolioData?.cash?.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Total P&L:</span>
              <span className={`font-semibold ${portfolioData?.profit_loss && portfolioData.profit_loss >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ${portfolioData?.profit_loss?.toFixed(2)}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Performance Metrics</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Total Return:</span>
              <span className={`font-semibold ${portfolioData?.profit_loss && portfolioData.profit_loss >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {portfolioData?.invested ? ((portfolioData.profit_loss / portfolioData.invested) * 100).toFixed(2) : '0'}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Positions:</span>
              <span className="font-semibold">{portfolioData?.position_count}</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button 
              onClick={() => setShowAddPositionModal(true)}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 flex items-center justify-center space-x-2"
            >
              <PlusIcon className="w-4 h-4" />
              <span>Add Position</span>
            </button>
            <button 
              onClick={handleRunAnalysis}
              disabled={isAnalysisLoading}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              {isAnalysisLoading ? (
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              ) : (
                <ChartBarSquareIcon className="w-4 h-4" />
              )}
              <span>{isAnalysisLoading ? 'Running...' : 'Run Analysis'}</span>
            </button>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-medium text-gray-900">Position Details</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Ticker
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Shares
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Avg Price
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Current Price
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Value
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  P&L
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Return %
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {portfolioData?.positions?.map((position, index) => {
                const returnPercent = ((position.current_price - position.avg_price) / position.avg_price) * 100
                
                return (
                  <tr key={index}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {position.ticker}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {position.shares}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      ${position.avg_price.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      ${position.current_price.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      ${position.value.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <span className={`flex items-center ${position.profit_loss >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {position.profit_loss >= 0 ? (
                          <ArrowUpIcon className="h-4 w-4 mr-1" />
                        ) : (
                          <ArrowDownIcon className="h-4 w-4 mr-1" />
                        )}
                        ${position.profit_loss.toFixed(2)}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <span className={returnPercent >= 0 ? 'text-green-600' : 'text-red-600'}>
                        {returnPercent.toFixed(2)}%
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Position Modal */}
      {showAddPositionModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-medium text-gray-900">Add New Position</h3>
                <button
                  onClick={() => setShowAddPositionModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XMarkIcon className="h-6 w-6" />
                </button>
              </div>
              
              <form onSubmit={handleAddPosition} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Ticker Symbol
                  </label>
                  <input
                    type="text"
                    value={newPosition.ticker}
                    onChange={(e) => setNewPosition({...newPosition, ticker: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="e.g., AAPL"
                    maxLength={5}
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Number of Shares
                  </label>
                  <input
                    type="number"
                    step="0.0001"
                    value={newPosition.shares}
                    onChange={(e) => setNewPosition({...newPosition, shares: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="e.g., 10"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Purchase Price
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    value={newPosition.price}
                    onChange={(e) => setNewPosition({...newPosition, price: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="e.g., 150.25"
                  />
                </div>
                
                <div className="flex space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => setShowAddPositionModal(false)}
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={isAddingPosition}
                    className="flex-1 px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isAddingPosition ? 'Adding...' : 'Add Position'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* Analysis Results Modal */}
      {showAnalysisModal && analysisResult && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-10 mx-auto p-5 border w-11/12 max-w-4xl shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-medium text-gray-900">Portfolio Analysis Results</h3>
                <button
                  onClick={() => setShowAnalysisModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XMarkIcon className="h-6 w-6" />
                </button>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Top Buys */}
                <div className="bg-green-50 rounded-lg p-4">
                  <h4 className="text-lg font-medium text-green-800 mb-3">Top Buy Recommendations</h4>
                  <div className="space-y-3">
                    {analysisResult.recommendations.top_buys.map((stock, index) => (
                      <div key={index} className="bg-white rounded p-3 border border-green-200">
                        <div className="flex justify-between items-center">
                          <span className="font-medium text-gray-900">{stock.ticker}</span>
                          <span className="text-sm text-gray-600">${stock.current_price}</span>
                        </div>
                        <div className="flex justify-between items-center mt-1">
                          <span className="text-sm text-green-600 font-medium">{stock.recommendation}</span>
                          <span className="text-sm text-gray-500">Score: {stock.personalized_score}/10</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Top Sells */}
                <div className="bg-red-50 rounded-lg p-4">
                  <h4 className="text-lg font-medium text-red-800 mb-3">Sell/Hold Recommendations</h4>
                  <div className="space-y-3">
                    {analysisResult.recommendations.top_sells.map((stock, index) => (
                      <div key={index} className="bg-white rounded p-3 border border-red-200">
                        <div className="flex justify-between items-center">
                          <span className="font-medium text-gray-900">{stock.ticker}</span>
                          <span className="text-sm text-gray-600">${stock.current_price}</span>
                        </div>
                        <div className="flex justify-between items-center mt-1">
                          <span className="text-sm text-red-600 font-medium">{stock.recommendation}</span>
                          <span className="text-sm text-gray-500">Score: {stock.personalized_score}/10</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Risk Analysis */}
              <div className="mt-6 bg-blue-50 rounded-lg p-4">
                <h4 className="text-lg font-medium text-blue-800 mb-3">Risk Analysis</h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {(analysisResult.recommendations.risk_analysis.diversification_score * 100).toFixed(0)}%
                    </div>
                    <div className="text-sm text-gray-600">Diversification Score</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {analysisResult.recommendations.risk_analysis.recommended_positions}
                    </div>
                    <div className="text-sm text-gray-600">Recommended Positions</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {analysisResult.recommendations.risk_analysis.risk_level}
                    </div>
                    <div className="text-sm text-gray-600">Risk Level</div>
                  </div>
                </div>
              </div>

              <div className="mt-6 flex justify-end">
                <button
                  onClick={() => setShowAnalysisModal(false)}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
} 