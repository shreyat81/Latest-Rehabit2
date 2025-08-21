'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useToast } from '@/components/ui/use-toast'
import { 
  ArrowLeft, 
  User, 
  Activity, 
  Calendar, 
  Target,
  Plus,
  Edit,
  Save,
  BarChart3,
  MessageCircle,
  FileText,
  TrendingUp
} from 'lucide-react'
import { api } from '@/lib/api'

interface PatientDetails {
  patient: any
  sessions: any[]
  therapy_plans: any[]
  weekly_accuracy: Array<{
    date: string
    accuracy: number
    sessions: number
  }>
}

export default function PatientDetailsPage() {
  const params = useParams()
  const router = useRouter()
  const { user } = useAuth()
  const { toast } = useToast()
  const [patientData, setPatientData] = useState<PatientDetails | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isCreatingPlan, setIsCreatingPlan] = useState(false)
  const [newPlan, setNewPlan] = useState({
    title: '',
    description: '',
    target_exercises: [] as string[]
  })

  const patientId = params.patientId as string
  const availableExercises = [
    'Arm Raises', 'Squats', 'Lunges', 'Shoulder Rolls', 
    'Leg Extensions', 'Bicep Curls', 'Push-up', 'Plank'
  ]

  useEffect(() => {
    if (patientId) {
      loadPatientData()
    }
  }, [patientId])

  const loadPatientData = async () => {
    try {
      const response = await api.get(`/doctor/patient/${patientId}`)
      setPatientData(response.data)
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load patient data',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const createTherapyPlan = async () => {
    if (!newPlan.title.trim() || newPlan.target_exercises.length === 0) {
      toast({
        title: 'Error',
        description: 'Please provide a title and select at least one exercise',
        variant: 'destructive'
      })
      return
    }

    try {
      setIsCreatingPlan(true)
      await api.post('/therapy-plan', {
        patient_id: parseInt(patientId),
        title: newPlan.title,
        description: newPlan.description,
        target_exercises: newPlan.target_exercises
      })

      toast({
        title: 'Success',
        description: 'Therapy plan created successfully',
        variant: 'success'
      })

      // Reset form and reload data
      setNewPlan({ title: '', description: '', target_exercises: [] })
      loadPatientData()
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to create therapy plan',
        variant: 'destructive'
      })
    } finally {
      setIsCreatingPlan(false)
    }
  }

  const toggleExercise = (exercise: string) => {
    setNewPlan(prev => ({
      ...prev,
      target_exercises: prev.target_exercises.includes(exercise)
        ? prev.target_exercises.filter(e => e !== exercise)
        : [...prev.target_exercises, exercise]
    }))
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const calculateAverageAccuracy = (sessions: any[]) => {
    if (sessions.length === 0) return 0
    const total = sessions.reduce((sum, session) => sum + session.accuracy_score, 0)
    return Math.round(total / sessions.length)
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner w-8 h-8"></div>
      </div>
    )
  }

  if (!patientData) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h3 className="text-lg font-medium mb-2">Patient not found</h3>
          <Button onClick={() => router.back()}>
            <ArrowLeft className="mr-2 h-4 w-4" />
            Go Back
          </Button>
        </div>
      </div>
    )
  }

  return (
    <ProtectedRoute requiredRole="doctor">
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navigation />
        
        <div className="container mx-auto px-4 py-8">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center space-x-4">
              <Button 
                variant="outline" 
                size="sm" 
                onClick={() => router.back()}
              >
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back
              </Button>
              <div className="flex items-center space-x-4">
                <div className="bg-primary/10 p-3 rounded-full">
                  <User className="h-6 w-6 text-primary" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                    {patientData.patient.name}
                  </h1>
                  <p className="text-gray-600 dark:text-gray-300">
                    {patientData.patient.email}
                  </p>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Badge variant="outline" className="flex items-center space-x-1">
                <span>🔥</span>
                <span>{patientData.patient.streak} day streak</span>
              </Badge>
              <Badge variant="secondary">
                {patientData.patient.points} points
              </Badge>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Sessions</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{patientData.sessions.length}</div>
                <p className="text-xs text-muted-foreground">All time</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Avg Accuracy</CardTitle>
                <Target className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {calculateAverageAccuracy(patientData.sessions)}%
                </div>
                <p className="text-xs text-muted-foreground">Form score</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">This Week</CardTitle>
                <Calendar className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {patientData.weekly_accuracy.reduce((sum, day) => sum + day.sessions, 0)}
                </div>
                <p className="text-xs text-muted-foreground">Sessions</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Active Plans</CardTitle>
                <FileText className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {patientData.therapy_plans.filter(plan => plan.is_active).length}
                </div>
                <p className="text-xs text-muted-foreground">Therapy plans</p>
              </CardContent>
            </Card>
          </div>

          {/* Main Content Tabs */}
          <Tabs defaultValue="overview" className="space-y-6">
            <TabsList>
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="sessions">Session History</TabsTrigger>
              <TabsTrigger value="plans">Therapy Plans</TabsTrigger>
              <TabsTrigger value="analytics">Analytics</TabsTrigger>
            </TabsList>

            <TabsContent value="overview" className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Recent Sessions */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Activity className="mr-2 h-5 w-5" />
                      Recent Sessions
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {patientData.sessions.slice(0, 5).map((session) => (
                      <div key={session.id} className="flex items-center justify-between p-3 border rounded mb-2">
                        <div>
                          <p className="font-medium">{session.exercise_name}</p>
                          <p className="text-sm text-muted-foreground">
                            {formatDate(session.created_at)}
                          </p>
                        </div>
                        <div className="text-right">
                          <Badge variant={session.accuracy_score >= 80 ? 'default' : 'secondary'}>
                            {session.accuracy_score.toFixed(1)}%
                          </Badge>
                          <p className="text-sm text-muted-foreground mt-1">
                            {session.reps} reps
                          </p>
                        </div>
                      </div>
                    ))}
                  </CardContent>
                </Card>

                {/* Weekly Progress Chart */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <BarChart3 className="mr-2 h-5 w-5" />
                      Weekly Progress
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {patientData.weekly_accuracy.map((day, index) => (
                        <div key={index} className="space-y-1">
                          <div className="flex justify-between text-sm">
                            <span>{new Date(day.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</span>
                            <span>{day.sessions} sessions - {day.accuracy.toFixed(1)}%</span>
                          </div>
                          <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                            <div 
                              className="bg-blue-600 h-2 rounded-full"
                              style={{ width: `${day.accuracy}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="sessions" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>All Exercise Sessions</CardTitle>
                  <CardDescription>
                    Complete history of patient's exercise sessions
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {patientData.sessions.map((session) => (
                      <div key={session.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3">
                            <div className="bg-primary/10 p-2 rounded">
                              <Activity className="h-4 w-4 text-primary" />
                            </div>
                            <div>
                              <p className="font-medium">{session.exercise_name}</p>
                              <p className="text-sm text-muted-foreground">
                                {formatDate(session.start_time)}
                                {session.end_time && ` - ${formatDate(session.end_time)}`}
                              </p>
                            </div>
                          </div>
                        </div>
                        
                        <div className="flex items-center space-x-4">
                          <div className="text-center">
                            <p className="text-sm font-medium">{session.reps}</p>
                            <p className="text-xs text-muted-foreground">Reps</p>
                          </div>
                          <Badge variant={session.accuracy_score >= 80 ? 'default' : 'secondary'}>
                            {session.accuracy_score.toFixed(1)}%
                          </Badge>
                        </div>
                      </div>
                    ))}
                    
                    {patientData.sessions.length === 0 && (
                      <div className="text-center py-8">
                        <Activity className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                        <p className="text-muted-foreground">No sessions recorded yet</p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="plans" className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Existing Plans */}
                <Card>
                  <CardHeader>
                    <CardTitle>Current Therapy Plans</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {patientData.therapy_plans.map((plan) => (
                        <div key={plan.id} className="border rounded-lg p-4">
                          <div className="flex items-start justify-between mb-2">
                            <h3 className="font-semibold">{plan.title}</h3>
                            <Badge variant={plan.is_active ? 'default' : 'secondary'}>
                              {plan.is_active ? 'Active' : 'Inactive'}
                            </Badge>
                          </div>
                          <p className="text-sm text-muted-foreground mb-3">
                            {plan.description}
                          </p>
                          <div className="flex flex-wrap gap-2">
                            {plan.target_exercises.map((exercise: string, index: number) => (
                              <Badge key={index} variant="outline">
                                {exercise}
                              </Badge>
                            ))}
                          </div>
                          <p className="text-xs text-muted-foreground mt-2">
                            Updated {new Date(plan.updated_at).toLocaleDateString()}
                          </p>
                        </div>
                      ))}
                      
                      {patientData.therapy_plans.length === 0 && (
                        <div className="text-center py-8">
                          <FileText className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                          <p className="text-muted-foreground">No therapy plans created yet</p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>

                {/* Create New Plan */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Plus className="mr-2 h-5 w-5" />
                      Create Therapy Plan
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <Label htmlFor="plan-title">Plan Title</Label>
                      <Input
                        id="plan-title"
                        placeholder="e.g., Lower Body Recovery Plan"
                        value={newPlan.title}
                        onChange={(e) => setNewPlan(prev => ({ ...prev, title: e.target.value }))}
                      />
                    </div>
                    
                    <div>
                      <Label htmlFor="plan-description">Description</Label>
                      <Textarea
                        id="plan-description"
                        placeholder="Describe the goals and focus of this therapy plan..."
                        value={newPlan.description}
                        onChange={(e) => setNewPlan(prev => ({ ...prev, description: e.target.value }))}
                        rows={3}
                      />
                    </div>
                    
                    <div>
                      <Label>Target Exercises</Label>
                      <div className="grid grid-cols-2 gap-2 mt-2">
                        {availableExercises.map((exercise) => (
                          <Button
                            key={exercise}
                            variant={newPlan.target_exercises.includes(exercise) ? 'default' : 'outline'}
                            size="sm"
                            onClick={() => toggleExercise(exercise)}
                          >
                            {exercise}
                          </Button>
                        ))}
                      </div>
                    </div>
                    
                    <Button 
                      onClick={createTherapyPlan}
                      disabled={isCreatingPlan}
                      className="w-full"
                    >
                      {isCreatingPlan ? (
                        <div className="spinner w-4 h-4 mr-2"></div>
                      ) : (
                        <Save className="mr-2 h-4 w-4" />
                      )}
                      Create Plan
                    </Button>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="analytics" className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <TrendingUp className="mr-2 h-5 w-5" />
                      Progress Trends
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="text-center p-6 border rounded-lg">
                        <div className="text-3xl font-bold text-green-600 mb-2">
                          {calculateAverageAccuracy(patientData.sessions)}%
                        </div>
                        <p className="text-sm text-muted-foreground">Overall Accuracy</p>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4">
                        <div className="text-center p-4 border rounded">
                          <div className="text-xl font-bold">{patientData.sessions.length}</div>
                          <p className="text-xs text-muted-foreground">Total Sessions</p>
                        </div>
                        
                        <div className="text-center p-4 border rounded">
                          <div className="text-xl font-bold">
                            {Math.round(patientData.sessions.reduce((sum, s) => sum + s.reps, 0) / Math.max(patientData.sessions.length, 1))}
                          </div>
                          <p className="text-xs text-muted-foreground">Avg Reps</p>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Exercise Distribution</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      {Array.from(new Set(patientData.sessions.map(s => s.exercise_name))).map((exercise) => {
                        const exerciseSessions = patientData.sessions.filter(s => s.exercise_name === exercise)
                        const percentage = (exerciseSessions.length / patientData.sessions.length) * 100
                        
                        return (
                          <div key={exercise} className="space-y-1">
                            <div className="flex justify-between text-sm">
                              <span>{exercise}</span>
                              <span>{exerciseSessions.length} sessions</span>
                            </div>
                            <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                              <div 
                                className="bg-blue-600 h-2 rounded-full"
                                style={{ width: `${percentage}%` }}
                              />
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </ProtectedRoute>
  )
}
