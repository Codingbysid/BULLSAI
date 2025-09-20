'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { 
  TagIcon, 
  ClockIcon, 
  CurrencyDollarIcon,
  ChartBarIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline'

interface UserGoal {
  id?: string
  user_id: string
  goal_type: 'retirement' | 'short_term' | 'long_term' | 'income' | 'growth' | 'preservation'
  target_amount: number
  current_amount: number
  time_horizon_years: number
  risk_tolerance: 'conservative' | 'moderate' | 'aggressive'
  monthly_contribution: number
  description: string
  priority: 'high' | 'medium' | 'low'
  created_at?: string
  updated_at?: string
}

interface UserGoalFormProps {
  userId: string
  onGoalSaved?: (goal: UserGoal) => void
  onCancel?: () => void
  initialGoal?: UserGoal
  isEditing?: boolean
}

export default function UserGoalForm({ 
  userId, 
  onGoalSaved, 
  onCancel, 
  initialGoal,
  isEditing = false 
}: UserGoalFormProps) {
  const [goal, setGoal] = useState<UserGoal>({
    user_id: userId,
    goal_type: 'growth',
    target_amount: 0,
    current_amount: 0,
    time_horizon_years: 10,
    risk_tolerance: 'moderate',
    monthly_contribution: 0,
    description: '',
    priority: 'medium',
    ...initialGoal
  })
  
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  const goalTypes = [
    { value: 'retirement', label: 'Retirement Planning', icon: TagIcon },
    { value: 'short_term', label: 'Short-term Goals', icon: ClockIcon },
    { value: 'long_term', label: 'Long-term Growth', icon: ChartBarIcon },
    { value: 'income', label: 'Income Generation', icon: CurrencyDollarIcon },
    { value: 'growth', label: 'Capital Growth', icon: ChartBarIcon },
    { value: 'preservation', label: 'Capital Preservation', icon: TagIcon }
  ]

  const riskTolerances = [
    { value: 'conservative', label: 'Conservative', description: 'Low risk, steady returns' },
    { value: 'moderate', label: 'Moderate', description: 'Balanced risk and return' },
    { value: 'aggressive', label: 'Aggressive', description: 'Higher risk, higher potential returns' }
  ]

  const priorities = [
    { value: 'high', label: 'High Priority', color: 'bg-red-100 text-red-800' },
    { value: 'medium', label: 'Medium Priority', color: 'bg-yellow-100 text-yellow-800' },
    { value: 'low', label: 'Low Priority', color: 'bg-green-100 text-green-800' }
  ]

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setError('')
    setSuccess(false)

    try {
      const endpoint = isEditing 
        ? `http://localhost:5001/api/goals/${goal.id}` 
        : 'http://localhost:5001/api/goals'
      
      const method = isEditing ? 'PUT' : 'POST'
      
      const response = await fetch(endpoint, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(goal)
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to save goal')
      }

      const savedGoal = await response.json()
      setSuccess(true)
      setGoal(savedGoal)
      
      if (onGoalSaved) {
        onGoalSaved(savedGoal)
      }

      // Reset form after successful save (unless editing)
      if (!isEditing) {
        setGoal({
          user_id: userId,
          goal_type: 'growth',
          target_amount: 0,
          current_amount: 0,
          time_horizon_years: 10,
          risk_tolerance: 'moderate',
          monthly_contribution: 0,
          description: '',
          priority: 'medium'
        })
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save goal')
    } finally {
      setIsLoading(false)
    }
  }

  const calculateProjectedValue = () => {
    const { current_amount, monthly_contribution, time_horizon_years, risk_tolerance } = goal
    
    // Simple projection based on risk tolerance
    const annualReturnRates = {
      conservative: 0.05, // 5%
      moderate: 0.08,     // 8%
      aggressive: 0.12    // 12%
    }
    
    const annualReturn = annualReturnRates[risk_tolerance]
    const months = time_horizon_years * 12
    const monthlyReturn = Math.pow(1 + annualReturn, 1/12) - 1
    
    let projectedValue = current_amount
    
    for (let i = 0; i < months; i++) {
      projectedValue = projectedValue * (1 + monthlyReturn) + monthly_contribution
    }
    
    return projectedValue
  }

  const projectedValue = calculateProjectedValue()
  const isOnTrack = projectedValue >= goal.target_amount

  return (
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <TagIcon className="h-6 w-6 text-blue-600" />
          <span>{isEditing ? 'Edit Investment Goal' : 'Set Investment Goal'}</span>
        </CardTitle>
      </CardHeader>
      
      <CardContent>
        {success && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center space-x-2">
            <CheckCircleIcon className="h-5 w-5 text-green-600" />
            <span className="text-green-800">
              {isEditing ? 'Goal updated successfully!' : 'Goal created successfully!'}
            </span>
          </div>
        )}

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center space-x-2">
            <ExclamationTriangleIcon className="h-5 w-5 text-red-600" />
            <span className="text-red-800">{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Goal Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Goal Type
            </label>
            <Select 
              options={goalTypes.map(type => ({ value: type.value, label: type.label }))}
              value={goal.goal_type} 
              onChange={(e) => setGoal({...goal, goal_type: e.target.value as UserGoal['goal_type']})}
              placeholder="Select goal type"
            />
          </div>

          {/* Financial Information */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Target Amount ($)
              </label>
              <Input
                type="number"
                value={goal.target_amount.toString()}
                onChange={(e) => setGoal({...goal, target_amount: parseFloat(e.target.value) || 0})}
                placeholder="100000"
                required
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Current Amount ($)
              </label>
              <Input
                type="number"
                value={goal.current_amount.toString()}
                onChange={(e) => setGoal({...goal, current_amount: parseFloat(e.target.value) || 0})}
                placeholder="10000"
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Time Horizon (Years)
              </label>
              <Input
                type="number"
                value={goal.time_horizon_years.toString()}
                onChange={(e) => setGoal({...goal, time_horizon_years: parseInt(e.target.value) || 0})}
                placeholder="10"
                required
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Monthly Contribution ($)
              </label>
              <Input
                type="number"
                value={goal.monthly_contribution.toString()}
                onChange={(e) => setGoal({...goal, monthly_contribution: parseFloat(e.target.value) || 0})}
                placeholder="500"
                required
              />
            </div>
          </div>

          {/* Risk Tolerance */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Risk Tolerance
            </label>
            <Select 
              options={riskTolerances.map(risk => ({ value: risk.value, label: risk.label }))}
              value={goal.risk_tolerance} 
              onChange={(e) => setGoal({...goal, risk_tolerance: e.target.value as UserGoal['risk_tolerance']})}
              placeholder="Select risk tolerance"
            />
          </div>

          {/* Priority */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Priority Level
            </label>
            <Select 
              options={priorities.map(priority => ({ value: priority.value, label: priority.label }))}
              value={goal.priority} 
              onChange={(e) => setGoal({...goal, priority: e.target.value as UserGoal['priority']})}
              placeholder="Select priority"
            />
          </div>

          {/* Description */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Description (Optional)
            </label>
            <Textarea
              value={goal.description}
              onChange={(e) => setGoal({...goal, description: e.target.value})}
              placeholder="Describe your investment goal..."
              rows={3}
            />
          </div>

          {/* Projection Preview */}
          {goal.target_amount > 0 && goal.current_amount > 0 && (
            <div className="p-4 bg-gray-50 rounded-lg">
              <h4 className="font-medium text-gray-900 mb-2">Projection Preview</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-gray-600">Projected Value:</span>
                  <div className="font-medium">${projectedValue.toLocaleString()}</div>
                </div>
                <div>
                  <span className="text-gray-600">Status:</span>
                  <div className={`font-medium ${isOnTrack ? 'text-green-600' : 'text-red-600'}`}>
                    {isOnTrack ? 'On Track' : 'Needs Adjustment'}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex justify-end space-x-3">
            {onCancel && (
              <Button 
                type="button" 
                variant="outline" 
                onClick={onCancel}
                disabled={isLoading}
              >
                Cancel
              </Button>
            )}
            <Button 
              type="submit" 
              disabled={isLoading}
              className="min-w-[100px]"
            >
              {isLoading ? (
                <div className="flex items-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Saving...</span>
                </div>
              ) : (
                isEditing ? 'Update Goal' : 'Create Goal'
              )}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  )
} 