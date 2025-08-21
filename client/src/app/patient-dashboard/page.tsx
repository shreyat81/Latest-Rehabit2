'use client'

import { useEffect, useState } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { ExerciseModal } from '@/components/ExerciseModal'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { Activity, Calendar, Target, Trophy, Flame, Play, BarChart3 } from 'lucide-react'
import Link from 'next/link'
import { api } from '@/lib/api'

interface DashboardData {
  patient: any
  recent_sessions: any[]
  therapy_plans: any[]
  today_sessions: any[]
  stats: {
    total_sessions: number
    average_accuracy: number
    today_completed: number
  }
}

export default function PatientDashboard() {
  const { user } = useAuth()
  const { socket } = useWebSocket()
  const { toast } = useToast()
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [isExerciseModalOpen, setIsExerciseModalOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (user?.id) {
      loadDashboardData()
      
      // Join patient room for real-time updates
      if (socket) {
        socket.emit('join_room', { room: `patient_${user.id}` })
        
        // Listen for real-time updates
        socket.on('therapy_plan_updated', handleTherapyPlanUpdate)
        socket.on('achievement_unlocked', handleAchievementUnlocked)
        
        return () => {
          socket.off('therapy_plan_updated')
          socket.off('achievement_unlocked')
        }
      }
    }
  }, [user, socket])

  const loadDashboardData = async () => {
    try {
      const response = await api.get(`/patient/dashboard/${user?.id}`)
      setDashboardData(response.data)
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load dashboard data',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleTherapyPlanUpdate = (data: any) => {
    toast({
      title: 'Therapy Plan Updated',
      description: 'Your doctor has updated your therapy plan'
    })
    loadDashboardData()
  }

  const handleAchievementUnlocked = (data: any) => {
    toast({
      title: '🎉 Achievement Unlocked!',
      description: 'You\'ve earned a new badge!'
    })
    // Add confetti effect
    createConfetti()
  }

  const createConfetti = () => {
    const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffa726']
    const confettiCount = 50
    
    for (let i = 0; i < confettiCount; i++) {
      const confetti = document.createElement('div')
      confetti.className = 'confetti fixed w-2 h-2 pointer-events-none z-50'
      confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)]
      confetti.style.left = Math.random() * 100 + 'vw'
      confetti.style.animationDelay = Math.random() * 3 + 's'
      document.body.appendChild(confetti)
      
      setTimeout(() => confetti.remove(), 3000)
    }
  }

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
          {/* Welcome Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Welcome back, {dashboardData?.patient.name}!
            </h1>
            <p className="text-gray-600 dark:text-gray-300 mt-2">
              Let's continue your recovery journey
            </p>
          </div>

          {/* Stats Overview */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Points</CardTitle>
                <Trophy className="h-4 w-4 text-yellow-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{dashboardData?.patient.points || 0}</div>
                <p className="text-xs text-muted-foreground">Keep earning!</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Streak</CardTitle>
                <Flame className="h-4 w-4 text-red-500 flame-animation" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{dashboardData?.patient.streak || 0}</div>
                <p className="text-xs text-muted-foreground">Days in a row</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Sessions</CardTitle>
                <Activity className="h-4 w-4 text-blue-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{dashboardData?.stats.total_sessions || 0}</div>
                <p className="text-xs text-muted-foreground">Completed</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Avg. Accuracy</CardTitle>
                <Target className="h-4 w-4 text-green-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{dashboardData?.stats.average_accuracy || 0}%</div>
                <p className="text-xs text-muted-foreground">Form score</p>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Today's Plan */}
            <div className="lg:col-span-2">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Calendar className="mr-2 h-5 w-5" />
                    Today's Plan
                  </CardTitle>
                  <CardDescription>
                    Complete {dashboardData?.today_sessions.length || 0} exercises today
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {dashboardData?.therapy_plans && dashboardData.therapy_plans.length > 0 ? (
                    <div className="space-y-4">
                      {dashboardData.therapy_plans.map((plan) => (
                        <div key={plan.id} className="border rounded-lg p-4">
                          <h3 className="font-semibold">{plan.title}</h3>
                          <p className="text-sm text-gray-600 dark:text-gray-300 mb-3">
                            {plan.description}
                          </p>
                          <div className="flex flex-wrap gap-2 mb-4">
                            {plan.target_exercises.map((exercise: string, index: number) => (
                              <Badge key={index} variant="secondary">
                                {exercise}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      ))}
                      
                      <Button onClick={() => setIsExerciseModalOpen(true)} className="w-full">
                        <Play className="mr-2 h-4 w-4" />
                        Start Exercise Session
                      </Button>
                    </div>
                  ) : (
                    <div className="text-center py-8">
                      <Activity className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                      <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
                        No therapy plan assigned
                      </h3>
                      <p className="text-gray-600 dark:text-gray-300 mb-4">
                        Contact your doctor to get a personalized therapy plan
                      </p>
                      <Button onClick={() => setIsExerciseModalOpen(true)}>
                        <Play className="mr-2 h-4 w-4" />
                        Start Free Exercise
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Quick Actions */}
            <div>
              <Card>
                <CardHeader>
                  <CardTitle>Quick Actions</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Link href="/progress">
                    <Button variant="outline" className="w-full justify-start">
                      <BarChart3 className="mr-2 h-4 w-4" />
                      View Progress
                    </Button>
                  </Link>
                  
                  <Link href="/rewards">
                    <Button variant="outline" className="w-full justify-start">
                      <Trophy className="mr-2 h-4 w-4" />
                      Rewards & Badges
                    </Button>
                  </Link>
                  
                  <Button 
                    variant="outline" 
                    className="w-full justify-start"
                    onClick={() => setIsExerciseModalOpen(true)}
                  >
                    <Play className="mr-2 h-4 w-4" />
                    Quick Exercise
                  </Button>
                </CardContent>
              </Card>

              {/* Recent Sessions */}
              <Card className="mt-6">
                <CardHeader>
                  <CardTitle>Recent Sessions</CardTitle>
                </CardHeader>
                <CardContent>
                  {dashboardData?.recent_sessions && dashboardData.recent_sessions.length > 0 ? (
                    <div className="space-y-3">
                      {dashboardData.recent_sessions.slice(0, 3).map((session) => (
                        <div key={session.id} className="flex items-center justify-between p-2 border rounded">
                          <div>
                            <p className="font-medium text-sm">{session.exercise_name}</p>
                            <p className="text-xs text-gray-600 dark:text-gray-300">
                              {new Date(session.created_at).toLocaleDateString()}
                            </p>
                          </div>
                          <Badge variant={session.accuracy_score >= 80 ? 'default' : 'secondary'}>
                            {session.accuracy_score.toFixed(1)}%
                          </Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-gray-600 dark:text-gray-300">
                      No recent sessions
                    </p>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>
        </div>

        <ExerciseModal 
          isOpen={isExerciseModalOpen}
          onClose={() => setIsExerciseModalOpen(false)}
        />
      </div>
    </ProtectedRoute>
  )
}
