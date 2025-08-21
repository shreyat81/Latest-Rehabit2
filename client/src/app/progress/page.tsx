'use client'

import { useEffect, useState } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { ProgressChart } from '@/components/ProgressChart'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { 
  TrendingUp, 
  Calendar, 
  Target, 
  Activity,
  BarChart3,
  Clock,
  Zap
} from 'lucide-react'
import { api } from '@/lib/api'

interface ProgressData {
  daily_progress: Array<{
    date: string
    sessions: number
    average_accuracy: number
    unique_exercises: number
  }>
  total_sessions: number
  average_accuracy: number
}

export default function ProgressPage() {
  const { user } = useAuth()
  const { toast } = useToast()
  const [progressData, setProgressData] = useState<ProgressData | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (user?.id) {
      loadProgressData()
    }
  }, [user])

  const loadProgressData = async () => {
    try {
      const response = await api.get(`/progress/${user?.id}`)
      setProgressData(response.data)
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load progress data',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const calculateWeeklyStats = () => {
    if (!progressData) return { sessions: 0, accuracy: 0, exercises: 0 }
    
    const lastWeek = progressData.daily_progress.slice(-7)
    const sessions = lastWeek.reduce((sum, day) => sum + day.sessions, 0)
    const accuracy = lastWeek.length > 0 
      ? lastWeek.reduce((sum, day) => sum + day.average_accuracy, 0) / lastWeek.length
      : 0
    const exercises = new Set(lastWeek.flatMap(() => ['exercise'])).size // Simplified for now
    
    return { sessions, accuracy: Math.round(accuracy), exercises }
  }

  const getStreak = () => {
    if (!progressData) return 0
    
    let streak = 0
    const today = new Date().toISOString().split('T')[0]
    
    for (let i = progressData.daily_progress.length - 1; i >= 0; i--) {
      const day = progressData.daily_progress[i]
      if (day.sessions > 0) {
        streak++
      } else {
        break
      }
    }
    
    return streak
  }

  const weeklyStats = calculateWeeklyStats()
  const currentStreak = getStreak()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner w-8 h-8"></div>
      </div>
    )
  }

  return (
    <ProtectedRoute requiredRole="patient">
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navigation />
        
        <div className="container mx-auto px-4 py-8">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Your Progress
            </h1>
            <p className="text-gray-600 dark:text-gray-300 mt-2">
              Track your recovery journey and celebrate your achievements
            </p>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">This Week</CardTitle>
                <Calendar className="h-4 w-4 text-blue-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{weeklyStats.sessions}</div>
                <p className="text-xs text-muted-foreground">Sessions completed</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Weekly Accuracy</CardTitle>
                <Target className="h-4 w-4 text-green-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{weeklyStats.accuracy}%</div>
                <p className="text-xs text-muted-foreground">Average form score</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Current Streak</CardTitle>
                <Zap className="h-4 w-4 text-yellow-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{currentStreak}</div>
                <p className="text-xs text-muted-foreground">Days in a row</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Sessions</CardTitle>
                <Activity className="h-4 w-4 text-purple-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{progressData?.total_sessions || 0}</div>
                <p className="text-xs text-muted-foreground">All time</p>
              </CardContent>
            </Card>
          </div>

          {/* Main Progress Chart */}
          {progressData ? (
            <ProgressChart data={progressData} />
          ) : (
            <Card>
              <CardContent className="flex items-center justify-center py-12">
                <div className="text-center">
                  <BarChart3 className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                  <h3 className="text-lg font-medium mb-2">No Progress Data Yet</h3>
                  <p className="text-muted-foreground">
                    Complete some exercise sessions to see your progress here
                  </p>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Milestones & Achievements */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mt-8">
            {/* Recent Milestones */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <TrendingUp className="mr-2 h-5 w-5" />
                  Recent Milestones
                </CardTitle>
                <CardDescription>
                  Your latest achievements and progress markers
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {progressData && progressData.total_sessions >= 10 && (
                    <div className="flex items-center space-x-3 p-3 border rounded-lg">
                      <div className="bg-green-100 dark:bg-green-900 p-2 rounded-full">
                        <Target className="h-4 w-4 text-green-600" />
                      </div>
                      <div>
                        <p className="font-medium">10 Sessions Milestone</p>
                        <p className="text-sm text-muted-foreground">
                          You've completed 10+ exercise sessions!
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {progressData && progressData.average_accuracy >= 80 && (
                    <div className="flex items-center space-x-3 p-3 border rounded-lg">
                      <div className="bg-blue-100 dark:bg-blue-900 p-2 rounded-full">
                        <Activity className="h-4 w-4 text-blue-600" />
                      </div>
                      <div>
                        <p className="font-medium">High Accuracy</p>
                        <p className="text-sm text-muted-foreground">
                          Maintained 80%+ average form accuracy
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {currentStreak >= 7 && (
                    <div className="flex items-center space-x-3 p-3 border rounded-lg">
                      <div className="bg-orange-100 dark:bg-orange-900 p-2 rounded-full">
                        <Zap className="h-4 w-4 text-orange-600" />
                      </div>
                      <div>
                        <p className="font-medium">Week Streak</p>
                        <p className="text-sm text-muted-foreground">
                          Exercised for 7+ days in a row
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {(!progressData || progressData.total_sessions === 0) && (
                    <div className="text-center py-8">
                      <TrendingUp className="mx-auto h-8 w-8 text-muted-foreground mb-2" />
                      <p className="text-muted-foreground">
                        Complete exercises to unlock milestones
                      </p>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Goals & Targets */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Target className="mr-2 h-5 w-5" />
                  Goals & Targets
                </CardTitle>
                <CardDescription>
                  Keep pushing towards your recovery goals
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Weekly Session Goal */}
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Weekly Sessions</span>
                      <span className="font-medium">{weeklyStats.sessions}/5</span>
                    </div>
                    <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${Math.min((weeklyStats.sessions / 5) * 100, 100)}%` }}
                      />
                    </div>
                  </div>

                  {/* Accuracy Goal */}
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Target Accuracy</span>
                      <span className="font-medium">{progressData?.average_accuracy.toFixed(1) || 0}%/85%</span>
                    </div>
                    <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-green-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${Math.min(((progressData?.average_accuracy || 0) / 85) * 100, 100)}%` }}
                      />
                    </div>
                  </div>

                  {/* Monthly Sessions Goal */}
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Monthly Sessions</span>
                      <span className="font-medium">{progressData?.total_sessions || 0}/20</span>
                    </div>
                    <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-purple-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${Math.min(((progressData?.total_sessions || 0) / 20) * 100, 100)}%` }}
                      />
                    </div>
                  </div>

                  <div className="pt-4 border-t">
                    <p className="text-sm text-muted-foreground">
                      Keep up the great work! Consistency is key to recovery.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  )
}
