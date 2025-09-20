'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  UserIcon, 
  ChartBarIcon, 
  ShieldCheckIcon,
  ArrowRightIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline'

// Import our API client
import { apiClient } from '@/utils/api'

interface UserProfile {
  risk_tolerance: string
  investment_goal: string
  profile_complete: boolean
}

const investmentGoals = [
  {
    id: 'Long-Term Growth',
    title: 'Long-Term Growth',
    description: 'Focus on stocks with high growth potential over 5+ years',
    icon: ChartBarIcon,
    color: 'bg-green-500'
  },
  {
    id: 'Capital Preservation',
    title: 'Capital Preservation',
    description: 'Prioritize stability and protect your investment capital',
    icon: ShieldCheckIcon,
    color: 'bg-blue-500'
  },
  {
    id: 'Short-Term Gains',
    title: 'Short-Term Gains',
    description: 'Seek quick profits from market movements and trends',
    icon: ArrowRightIcon,
    color: 'bg-purple-500'
  },
  {
    id: 'Income Generation',
    title: 'Income Generation',
    description: 'Focus on dividend-paying stocks for regular income',
    icon: UserIcon,
    color: 'bg-orange-500'
  }
]

const riskLevels = [
  {
    id: 'Low',
    title: 'Low Risk',
    description: 'Conservative approach, minimal volatility',
    color: 'bg-green-100 text-green-800'
  },
  {
    id: 'Medium',
    title: 'Medium Risk',
    description: 'Balanced approach, moderate volatility',
    color: 'bg-yellow-100 text-yellow-800'
  },
  {
    id: 'High',
    title: 'High Risk',
    description: 'Aggressive approach, high volatility',
    color: 'bg-red-100 text-red-800'
  }
]

export default function ProfileSetup() {
  const router = useRouter()
  const [selectedGoal, setSelectedGoal] = useState<string>('')
  const [selectedRisk, setSelectedRisk] = useState<string>('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [currentProfile, setCurrentProfile] = useState<UserProfile | null>(null)

  const userId = 'default_user' // In a real app, this would come from auth

  useEffect(() => {
    loadCurrentProfile()
  }, [])

  const loadCurrentProfile = async () => {
    try {
      const response = await apiClient.getUserProfile(userId)
      if (response.success && response.profile) {
        setCurrentProfile(response.profile)
        if (response.profile.profile_complete) {
          setSelectedGoal(response.profile.investment_goal)
          setSelectedRisk(response.profile.risk_tolerance)
        }
      }
    } catch (err) {
      console.error('Failed to load profile:', err)
    }
  }

  const handleSubmit = async () => {
    if (!selectedGoal || !selectedRisk) {
      setError('Please select both an investment goal and risk tolerance')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const profileData = {
        user_id: userId,
        investment_goal: selectedGoal,
        risk_tolerance: selectedRisk
      }

      let response
      if (currentProfile?.profile_complete) {
        // Update existing profile
        response = await apiClient.updateUserProfile(profileData)
      } else {
        // Create new profile
        response = await apiClient.createUserProfile(profileData)
      }

      if (response.success) {
        // Redirect to dashboard
        router.push('/dashboard')
      } else {
        setError(response.error || 'Failed to save profile')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save profile')
    } finally {
      setLoading(false)
    }
  }

  const isFormValid = selectedGoal && selectedRisk

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-4">
            {currentProfile?.profile_complete ? 'Update Your Profile' : 'Create Your Investment Profile'}
          </h1>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Help us provide personalized investment recommendations by telling us about your goals and risk tolerance.
          </p>
        </div>

        {/* Progress Indicator */}
        <div className="flex justify-center mb-8">
          <div className="flex items-center space-x-4">
            <div className="flex items-center">
              <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                <CheckCircleIcon className="w-5 h-5 text-white" />
              </div>
              <span className="ml-2 text-white">Account Created</span>
            </div>
            <div className="w-16 h-1 bg-blue-600"></div>
            <div className="flex items-center">
              <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                <span className="text-white font-bold">2</span>
              </div>
              <span className="ml-2 text-white">Profile Setup</span>
            </div>
            <div className="w-16 h-1 bg-gray-600"></div>
            <div className="flex items-center">
              <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
                <span className="text-gray-400 font-bold">3</span>
              </div>
              <span className="ml-2 text-gray-400">Start Investing</span>
            </div>
          </div>
        </div>

        {/* Investment Goals */}
        <Card className="mb-8 bg-white/10 border-white/20">
          <CardHeader>
            <CardTitle className="text-white text-2xl">What&apos;s your primary investment goal?</CardTitle>
            <p className="text-gray-300">Select the goal that best describes your investment strategy</p>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {investmentGoals.map((goal) => (
                <div
                  key={goal.id}
                  onClick={() => setSelectedGoal(goal.id)}
                  className={`p-6 rounded-lg border-2 cursor-pointer transition-all duration-200 ${
                    selectedGoal === goal.id
                      ? 'border-blue-500 bg-blue-500/10'
                      : 'border-gray-600 bg-white/5 hover:border-gray-500'
                  }`}
                >
                  <div className="flex items-start space-x-4">
                    <div className={`w-12 h-12 rounded-lg ${goal.color} flex items-center justify-center`}>
                      <goal.icon className="w-6 h-6 text-white" />
                    </div>
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-white mb-2">{goal.title}</h3>
                      <p className="text-gray-300 text-sm">{goal.description}</p>
                    </div>
                    {selectedGoal === goal.id && (
                      <CheckCircleIcon className="w-6 h-6 text-blue-500" />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Risk Tolerance */}
        <Card className="mb-8 bg-white/10 border-white/20">
          <CardHeader>
            <CardTitle className="text-white text-2xl">What&apos;s your risk tolerance?</CardTitle>
            <p className="text-gray-300">How comfortable are you with investment volatility?</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {riskLevels.map((risk) => (
                <div
                  key={risk.id}
                  onClick={() => setSelectedRisk(risk.id)}
                  className={`p-6 rounded-lg border-2 cursor-pointer transition-all duration-200 ${
                    selectedRisk === risk.id
                      ? 'border-blue-500 bg-blue-500/10'
                      : 'border-gray-600 bg-white/5 hover:border-gray-500'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      <Badge className={risk.color}>{risk.title}</Badge>
                      <div>
                        <h3 className="text-lg font-semibold text-white">{risk.title}</h3>
                        <p className="text-gray-300 text-sm">{risk.description}</p>
                      </div>
                    </div>
                    {selectedRisk === risk.id && (
                      <CheckCircleIcon className="w-6 h-6 text-blue-500" />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-lg">
            <p className="text-red-400">{error}</p>
          </div>
        )}

        {/* Submit Button */}
        <div className="flex justify-center">
          <Button
            onClick={handleSubmit}
            disabled={!isFormValid || loading}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-8 py-3 text-lg font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <div className="flex items-center space-x-2">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                <span>Saving Profile...</span>
              </div>
            ) : (
              <div className="flex items-center space-x-2">
                <span>{currentProfile?.profile_complete ? 'Update Profile' : 'Complete Setup'}</span>
                <ArrowRightIcon className="w-5 h-5" />
              </div>
            )}
          </Button>
        </div>

        {/* Skip Option */}
        {!currentProfile?.profile_complete && (
          <div className="text-center mt-6">
            <button
              onClick={() => router.push('/dashboard')}
              className="text-gray-400 hover:text-white transition-colors"
            >
              Skip for now - I&apos;ll set this up later
            </button>
          </div>
        )}
      </div>
    </div>
  )
} 