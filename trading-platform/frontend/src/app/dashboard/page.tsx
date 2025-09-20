'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  ChartBarIcon, 
  CurrencyDollarIcon, 
  ArrowTrendingUpIcon, 
  ArrowTrendingDownIcon,
  ArrowUpIcon,
  ArrowDownIcon,
  UserIcon
} from '@heroicons/react/24/outline'

// Import our API client
import { apiClient, DashboardData, Recommendation, StockQuote } from '@/utils/api'

export default function Dashboard() {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [stockQuotes, setStockQuotes] = useState<StockQuote[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [userProfile, setUserProfile] = useState<any>(null)

  const userId = 'default_user' // In a real app, this would come from auth

  useEffect(() => {
    loadDashboardData()
    loadStockQuotes()
    loadUserProfile()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      const data = await apiClient.getDashboardData(userId)
      setDashboardData(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  const loadStockQuotes = async () => {
    try {
      const tickers = ['AAPL', 'MSFT', 'TSLA', 'VOO']
      const quotes = await Promise.all(
        tickers.map(ticker => apiClient.getStockQuote(ticker))
      )
      setStockQuotes(quotes)
    } catch (err) {
      console.error('Failed to load stock quotes:', err)
    }
  }

  const loadUserProfile = async () => {
    try {
      const response = await apiClient.getUserProfile(userId)
      if (response.success) {
        setUserProfile(response.profile)
      }
    } catch (err) {
      console.error('Failed to load user profile:', err)
    }
  }

  const handleRecommendationAction = async (recommendationId: string, action: 'accept' | 'reject') => {
    try {
      if (action === 'accept') {
        await apiClient.acceptRecommendation(recommendationId, userId)
      } else {
        await apiClient.rejectRecommendation(recommendationId, userId)
      }
      
      // Reload dashboard data to get updated recommendations
      await loadDashboardData()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process recommendation')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="text-lg text-red-600 mb-4">Error: {error}</div>
          <Button onClick={loadDashboardData}>Retry</Button>
        </div>
      </div>
    )
  }

  if (!dashboardData) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-lg">No data available</div>
      </div>
    )
  }

  const { portfolio, positions, performance, recommendations, profile } = dashboardData

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI Trading Dashboard</h1>
        <p className="text-gray-600">Welcome to your AI-powered trading assistant</p>
      </div>

      {/* Profile Status */}
      {userProfile && (
        <Card className="bg-gradient-to-r from-blue-50 to-purple-50 border-blue-200">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <UserIcon className="w-5 h-5 text-blue-600" />
              <span>Investment Profile</span>
              {userProfile.profile_complete ? (
                <Badge className="bg-green-100 text-green-800">Complete</Badge>
              ) : (
                <Badge className="bg-yellow-100 text-yellow-800">Incomplete</Badge>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent>
            {userProfile.profile_complete ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Investment Goal</p>
                  <p className="font-semibold text-gray-900">{userProfile.investment_goal}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Risk Tolerance</p>
                  <p className="font-semibold text-gray-900">{userProfile.risk_tolerance}</p>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600">Complete your profile to get personalized recommendations</p>
                  <p className="text-sm text-gray-500">Your AI recommendations will be tailored to your goals and risk tolerance</p>
                </div>
                <Button 
                  onClick={() => window.location.href = '/dashboard/setup'}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  Complete Profile
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      )}
      
      {/* Portfolio Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Portfolio Value</CardTitle>
            <CurrencyDollarIcon className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${portfolio.total_value?.toLocaleString() || '0'}</div>
            {performance && typeof performance.total_return !== 'undefined' ? (
              <div className={`text-sm ${performance.total_return >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {performance.total_return >= 0 ? '+' : ''}${performance.total_return.toLocaleString()} ({performance.total_return_percent.toFixed(2)}%)
              </div>
            ) : (
              <div className="text-sm text-gray-600">Data unavailable</div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Cash Balance</CardTitle>
            <ChartBarIcon className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${portfolio.cash?.toLocaleString() || '0'}</div>
            <div className="text-sm text-gray-600">Available for trading</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Sharpe Ratio</CardTitle>
            <ArrowTrendingUpIcon className="h-4 w-4 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {performance && typeof performance.sharpe_ratio !== 'undefined' 
                ? performance.sharpe_ratio.toFixed(2) 
                : 'N/A'
              }
            </div>
            <div className="text-sm text-gray-600">Risk-adjusted return</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">AI Recommendations</CardTitle>
            <ChartBarIcon className="h-4 w-4 text-orange-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{recommendations.length}</div>
            <div className="text-sm text-gray-600">Pending reviews</div>
          </CardContent>
        </Card>
      </div>

      {/* Market Overview */}
      <Card>
        <CardHeader>
          <CardTitle>Market Overview</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {stockQuotes.map((quote) => (
              <div key={quote.ticker} className="flex justify-between items-center p-3 border rounded-lg">
                <div>
                  <div className="font-semibold">{quote.ticker}</div>
                  <div className="text-sm text-gray-600">{quote.data_source}</div>
                </div>
                <div className="text-right">
                  <div className="font-semibold">${quote.price.toFixed(2)}</div>
                  <div className={`text-sm ${quote.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {quote.change >= 0 ? '+' : ''}{quote.change.toFixed(2)} ({quote.change_percent})
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Portfolio Positions */}
      <Card>
        <CardHeader>
          <CardTitle>Portfolio Positions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-2">Symbol</th>
                  <th className="text-right p-2">Shares</th>
                  <th className="text-right p-2">Avg Price</th>
                  <th className="text-right p-2">Current Price</th>
                  <th className="text-right p-2">Market Value</th>
                  <th className="text-right p-2">Unrealized P&L</th>
                </tr>
              </thead>
              <tbody>
                {positions.map((position) => (
                  <tr key={position.ticker} className="border-b">
                    <td className="p-2 font-semibold">{position.ticker}</td>
                    <td className="p-2 text-right">{position.shares}</td>
                    <td className="p-2 text-right">${position.avg_price.toFixed(2)}</td>
                    <td className="p-2 text-right">${position.current_price.toFixed(2)}</td>
                    <td className="p-2 text-right">${position.market_value.toLocaleString()}</td>
                    <td className={`p-2 text-right font-semibold ${position.unrealized_pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {position.unrealized_pnl >= 0 ? '+' : ''}${position.unrealized_pnl.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* AI Recommendations */}
      <Card>
        <CardHeader>
          <CardTitle>AI Trading Recommendations</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recommendations.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                No pending recommendations
              </div>
            ) : (
              recommendations.map((recommendation) => (
                <div key={recommendation.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div>
                    <div className="font-semibold">
                      {recommendation.action.toUpperCase()} {recommendation.ticker}
                    </div>
                    <div className="text-sm text-gray-600">{recommendation.reasoning}</div>
                    <div className="flex gap-2 mt-2">
                      <Badge variant="info">Confidence: {(recommendation.confidence * 100).toFixed(0)}%</Badge>
                      <Badge variant="warning">Risk: {recommendation.risk_level}</Badge>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <Button 
                      size="sm" 
                      className="bg-green-600 hover:bg-green-700"
                      onClick={() => handleRecommendationAction(recommendation.id, 'accept')}
                    >
                      Accept
                    </Button>
                    <Button 
                      size="sm" 
                      variant="outline"
                      onClick={() => handleRecommendationAction(recommendation.id, 'reject')}
                    >
                      Reject
                    </Button>
                  </div>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
} 