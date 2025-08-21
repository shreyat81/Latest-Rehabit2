'use client'

import { useEffect, useState } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { PatientTable } from '@/components/PatientTable'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { 
  Users, 
  Activity, 
  TrendingUp, 
  Calendar,
  Plus,
  Stethoscope,
  BarChart3,
  Clock
} from 'lucide-react'
import { api } from '@/lib/api'
import { useRouter } from 'next/navigation'

interface DoctorStats {
  total_patients: number
  active_today: number
  total_sessions: number
  average_progress: number
}

export default function DoctorDashboard() {
  const { user } = useAuth()
  const { socket } = useWebSocket()
  const { toast } = useToast()
  const router = useRouter()
  const [patientsRefresh, setPatientsRefresh] = useState(0)
  const [stats, setStats] = useState<DoctorStats>({
    total_patients: 0,
    active_today: 0,
    total_sessions: 0,
    average_progress: 0
  })
  const [recentActivity, setRecentActivity] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    loadDashboardData()
    
    // Join doctor room for real-time updates
    if (socket && user) {
      socket.send(JSON.stringify({
        event: 'join_room',
        data: { room: `doctor_${user.id}` }
      }))
    }
  }, [user, socket])

  const loadDashboardData = async () => {
    try {
      // Load patients to calculate stats
      const patientsResponse = await api.get('/doctor/patients')
      const patients = patientsResponse.data.patients || []
      
      // Calculate stats
      const totalPatients = patients.length
      const activeToday = patients.filter((p: any) => 
        p.latest_session && 
        new Date(p.latest_session.created_at) > new Date(Date.now() - 24 * 60 * 60 * 1000)
      ).length
      
      const totalSessions = patients.reduce((sum: number, p: any) => sum + p.total_sessions, 0)
      const averageProgress = patients.length > 0 
        ? patients.reduce((sum: number, p: any) => sum + p.progress_percentage, 0) / patients.length
        : 0

      setStats({
        total_patients: totalPatients,
        active_today: activeToday,
        total_sessions: totalSessions,
        average_progress: Math.round(averageProgress)
      })

      // Set recent activity (latest sessions from all patients)
      const recentSessions = patients
        .filter((p: any) => p.latest_session)
        .map((p: any) => ({
          ...p.latest_session,
          patient_name: p.name
        }))
        .sort((a: any, b: any) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
        .slice(0, 5)
      
      setRecentActivity(recentSessions)
      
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

  const formatLastActive = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffInHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))
    
    if (diffInHours < 1) return 'Just now'
    if (diffInHours < 24) return `${diffInHours}h ago`
    
    const days = Math.floor(diffInHours / 24)
    return `${days}d ago`
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="spinner w-8 h-8"></div>
      </div>
    )
  }

  const handleCreateTherapyPlan = async () => {
    try {
      const patientIdStr = window.prompt('Enter Patient ID:')
      if (!patientIdStr) return
      const patient_id = parseInt(patientIdStr, 10)
      if (Number.isNaN(patient_id)) {
        toast({ title: 'Invalid input', description: 'Patient ID must be a number', variant: 'destructive' })
        return
      }

      const title = window.prompt('Plan title:') || ''
      if (!title.trim()) {
        toast({ title: 'Title required', description: 'Please provide a plan title', variant: 'destructive' })
        return
      }

      const description = window.prompt('Description (optional):') || ''
      const targetsStr = window.prompt('Target exercises (comma separated, optional):') || ''
      const target_exercises = targetsStr
        .split(',')
        .map((s) => s.trim())
        .filter((s) => s.length > 0)

      await api.post('/therapy-plan', { patient_id, title, description, target_exercises })
      toast({ title: 'Success', description: 'Therapy plan created successfully' })
      // Refresh dashboard data
      loadDashboardData()
      setPatientsRefresh((v) => v + 1)
    } catch (error: any) {
      toast({ title: 'Error', description: error?.message || 'Failed to create therapy plan', variant: 'destructive' })
    }
  }

  const handleAddNewPatient = () => {
    router.push('/register?role=patient')
  }

  const handleViewAnalytics = () => {
    toast({ title: 'Analytics', description: 'Analytics view coming soon' })
  }

  const handleScheduleReview = () => {
    toast({ title: 'Schedule Review', description: 'Scheduling feature coming soon' })
  }

  return (
    <ProtectedRoute requiredRole="doctor">
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navigation />
        
        <div className="container mx-auto px-4 py-8">
          {/* Welcome Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Welcome back, {user?.name}!
            </h1>
            <p className="text-gray-600 dark:text-gray-300 mt-2">
              Monitor your patients' progress and manage therapy plans
            </p>
          </div>

          {/* Stats Overview */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Patients</CardTitle>
                <Users className="h-4 w-4 text-blue-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.total_patients}</div>
                <p className="text-xs text-muted-foreground">Under your care</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Active Today</CardTitle>
                <Activity className="h-4 w-4 text-green-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.active_today}</div>
                <p className="text-xs text-muted-foreground">Patients exercised today</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Sessions</CardTitle>
                <BarChart3 className="h-4 w-4 text-purple-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.total_sessions}</div>
                <p className="text-xs text-muted-foreground">All patients combined</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Avg Progress</CardTitle>
                <TrendingUp className="h-4 w-4 text-yellow-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.average_progress}%</div>
                <p className="text-xs text-muted-foreground">Patient progress rate</p>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Patients List */}
            <div className="lg:col-span-2">
              <div className="flex justify-end mb-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setPatientsRefresh((v) => v + 1)
                    loadDashboardData()
                  }}
                >
                  Refresh
                </Button>
              </div>
              <PatientTable refreshToken={patientsRefresh} />
            </div>

            {/* Sidebar with Recent Activity */}
            <div className="space-y-6">
              {/* Quick Actions */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Stethoscope className="mr-2 h-5 w-5" />
                    Quick Actions
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Button className="w-full justify-start" variant="outline" onClick={handleCreateTherapyPlan}>
                    <Plus className="mr-2 h-4 w-4" />
                    Create Therapy Plan
                  </Button>
                  
                  <Button className="w-full justify-start" variant="outline" onClick={handleAddNewPatient}>
                    <Users className="mr-2 h-4 w-4" />
                    Add New Patient
                  </Button>
                  
                  <Button className="w-full justify-start" variant="outline" onClick={handleViewAnalytics}>
                    <BarChart3 className="mr-2 h-4 w-4" />
                    View Analytics
                  </Button>
                  
                  <Button className="w-full justify-start" variant="outline" onClick={handleScheduleReview}>
                    <Calendar className="mr-2 h-4 w-4" />
                    Schedule Review
                  </Button>
                </CardContent>
              </Card>

              {/* Recent Patient Activity */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Clock className="mr-2 h-5 w-5" />
                    Recent Activity
                  </CardTitle>
                  <CardDescription>
                    Latest patient exercise sessions
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {recentActivity.length > 0 ? (
                    <div className="space-y-3">
                      {recentActivity.map((activity, index) => (
                        <div key={index} className="flex items-center justify-between p-3 border rounded">
                          <div className="flex-1">
                            <p className="font-medium text-sm">{activity.patient_name}</p>
                            <p className="text-xs text-muted-foreground">
                              {activity.exercise_name}
                            </p>
                            <p className="text-xs text-muted-foreground">
                              {formatLastActive(activity.created_at)}
                            </p>
                          </div>
                          <Badge 
                            variant={activity.accuracy_score >= 80 ? 'default' : 'secondary'}
                            className="text-xs"
                          >
                            {activity.accuracy_score?.toFixed(1) || 0}%
                          </Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-4">
                      <Activity className="mx-auto h-8 w-8 text-muted-foreground mb-2" />
                      <p className="text-sm text-muted-foreground">
                        No recent activity
                      </p>
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Today's Schedule */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Calendar className="mr-2 h-5 w-5" />
                    Today's Schedule
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="text-center py-4">
                      <Calendar className="mx-auto h-8 w-8 text-muted-foreground mb-2" />
                      <p className="text-sm text-muted-foreground">
                        No appointments scheduled
                      </p>
                      <Button variant="outline" size="sm" className="mt-2">
                        Schedule Review
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  )
}
