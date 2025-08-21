'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { VideoFeed } from '@/components/VideoFeed'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { 
  ArrowLeft, 
  Info, 
  Target, 
  Clock, 
  Activity,
  CheckCircle,
  AlertCircle
} from 'lucide-react'
import { api } from '@/lib/api'

const exerciseInstructions: Record<string, any> = {
  'Arm Raises': {
    description: 'Strengthen shoulder and arm muscles with controlled movements',
    instructions: [
      'Stand with feet shoulder-width apart',
      'Keep your arms straight and raise them to shoulder height',
      'Hold for 2 seconds, then lower slowly',
      'Maintain good posture throughout'
    ],
    tips: [
      'Don\'t rush the movement',
      'Keep your core engaged',
      'Stop if you feel pain'
    ]
  },
  'Squats': {
    description: 'Build leg strength and improve lower body mobility',
    instructions: [
      'Stand with feet shoulder-width apart',
      'Lower your body by bending knees and hips',
      'Keep your chest up and back straight',
      'Push through heels to return to start'
    ],
    tips: [
      'Don\'t let knees cave inward',
      'Go only as low as comfortable',
      'Keep weight on your heels'
    ]
  },
  'Lunges': {
    description: 'Enhance balance, coordination, and leg strength',
    instructions: [
      'Step forward with one leg',
      'Lower your body until both knees are 90 degrees',
      'Keep front knee over ankle',
      'Push back to starting position'
    ],
    tips: [
      'Keep torso upright',
      'Don\'t let front knee go past toes',
      'Control the movement'
    ]
  },
  'Shoulder Rolls': {
    description: 'Improve shoulder flexibility and reduce tension',
    instructions: [
      'Stand tall with arms at your sides',
      'Slowly roll shoulders forward in circles',
      'Complete 10 rolls forward, then backward',
      'Keep movements smooth and controlled'
    ],
    tips: [
      'Don\'t rush the movement',
      'Focus on full range of motion',
      'Breathe deeply throughout'
    ]
  }
}

export default function ExercisePage() {
  const params = useParams()
  const router = useRouter()
  const { user } = useAuth()
  const { socket } = useWebSocket()
  const { toast } = useToast()
  const [sessionData, setSessionData] = useState<any>(null)
  const [isSessionActive, setIsSessionActive] = useState(false)
  const [sessionStartTime, setSessionStartTime] = useState<Date | null>(null)
  const [currentStats, setCurrentStats] = useState({
    reps: 0,
    accuracy: 0,
    duration: 0
  })

  const exerciseName = decodeURIComponent(params.name as string)
  const exerciseInfo = exerciseInstructions[exerciseName] || {
    description: 'Therapeutic exercise with AI guidance',
    instructions: ['Follow the AI guidance on screen', 'Maintain proper form', 'Stop if you experience pain'],
    tips: ['Listen to your body', 'Focus on quality over quantity']
  }

  useEffect(() => {
    if (socket && user) {
      // Listen for session events
      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          handleSocketMessage(data)
        } catch (error) {
          console.error('Error parsing socket message:', error)
        }
      }
    }
  }, [socket, user])

  const handleSocketMessage = (message: any) => {
    switch (message.event) {
      case 'exercise_feedback':
        if (message.data.patient_id === user?.id) {
          setCurrentStats(prev => ({
            ...prev,
            accuracy: message.data.accuracy
          }))
        }
        break
      
      case 'session_completed':
        if (message.data.patient_id === user?.id) {
          setIsSessionActive(false)
          handleSessionEnd(message.data)
        }
        break
    }
  }

  const handleSessionEnd = (data: any) => {
    setSessionData(data)
    toast({
      title: 'Session Completed!',
      description: 'Great work! Your session has been saved.',
      variant: 'success'
    })

    // Redirect back to dashboard after 3 seconds
    setTimeout(() => {
      router.push('/patient-dashboard')
    }, 3000)
  }

  const startSession = () => {
    setIsSessionActive(true)
    setSessionStartTime(new Date())
    setCurrentStats({ reps: 0, accuracy: 0, duration: 0 })
  }

  const endSession = async () => {
    try {
      await api.get('/stop_camera')
      setIsSessionActive(false)
      
      // Calculate session duration
      const duration = sessionStartTime ? 
        Math.floor((Date.now() - sessionStartTime.getTime()) / 1000) : 0

      // Submit session data
      await api.post('/session/submit', {
        patient_id: user?.id,
        exercise_name: exerciseName,
        start_time: sessionStartTime?.toISOString(),
        reps: currentStats.reps,
        accuracy_score: currentStats.accuracy,
        notes: ''
      })

      toast({
        title: 'Session Ended',
        description: 'Your progress has been saved!',
        variant: 'success'
      })

      // Redirect to dashboard
      router.push('/patient-dashboard')
      
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to end session properly',
        variant: 'destructive'
      })
    }
  }

  // Update duration counter
  useEffect(() => {
    let interval: NodeJS.Timeout
    if (isSessionActive && sessionStartTime) {
      interval = setInterval(() => {
        setCurrentStats(prev => ({
          ...prev,
          duration: Math.floor((Date.now() - sessionStartTime.getTime()) / 1000)
        }))
      }, 1000)
    }
    return () => clearInterval(interval)
  }, [isSessionActive, sessionStartTime])

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  return (
    <ProtectedRoute requiredRole="patient">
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
              <div>
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                  {exerciseName}
                </h1>
                <p className="text-gray-600 dark:text-gray-300 mt-1">
                  {exerciseInfo.description}
                </p>
              </div>
            </div>
            
            <Badge variant={isSessionActive ? 'default' : 'secondary'}>
              {isSessionActive ? 'Active Session' : 'Ready to Start'}
            </Badge>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
            {/* Video Feed - Main Content */}
            <div className="lg:col-span-3">
              {isSessionActive && user ? (
                <VideoFeed 
                  exerciseName={exerciseName}
                  patientId={user.id}
                  onSessionEnd={handleSessionEnd}
                />
              ) : (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Activity className="mr-2 h-5 w-5" />
                      Exercise Setup
                    </CardTitle>
                    <CardDescription>
                      Get ready to start your {exerciseName} session
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="aspect-video bg-gray-100 dark:bg-gray-800 rounded-lg flex items-center justify-center mb-6">
                      <div className="text-center">
                        <Activity className="mx-auto h-16 w-16 text-gray-400 mb-4" />
                        <h3 className="text-lg font-medium mb-2">Ready to Begin</h3>
                        <p className="text-gray-600 dark:text-gray-300 mb-4">
                          Position yourself in front of the camera and click start
                        </p>
                        <Button onClick={startSession} size="lg">
                          <Activity className="mr-2 h-5 w-5" />
                          Start Exercise Session
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Session Stats */}
              {isSessionActive && (
                <div className="grid grid-cols-3 gap-4 mt-6">
                  <Card>
                    <CardContent className="p-4 text-center">
                      <div className="text-2xl font-bold">{formatDuration(currentStats.duration)}</div>
                      <p className="text-sm text-muted-foreground">Duration</p>
                    </CardContent>
                  </Card>
                  
                  <Card>
                    <CardContent className="p-4 text-center">
                      <div className="text-2xl font-bold">{currentStats.reps}</div>
                      <p className="text-sm text-muted-foreground">Reps</p>
                    </CardContent>
                  </Card>
                  
                  <Card>
                    <CardContent className="p-4 text-center">
                      <div className="text-2xl font-bold">{currentStats.accuracy.toFixed(1)}%</div>
                      <p className="text-sm text-muted-foreground">Accuracy</p>
                    </CardContent>
                  </Card>
                </div>
              )}
            </div>

            {/* Instructions Sidebar */}
            <div className="space-y-6">
              {/* Exercise Instructions */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Info className="mr-2 h-5 w-5" />
                    Instructions
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <ol className="space-y-2">
                    {exerciseInfo.instructions.map((instruction: string, index: number) => (
                      <li key={index} className="flex items-start space-x-2">
                        <span className="bg-primary/10 text-primary rounded-full w-6 h-6 flex items-center justify-center text-sm font-medium flex-shrink-0 mt-0.5">
                          {index + 1}
                        </span>
                        <span className="text-sm">{instruction}</span>
                      </li>
                    ))}
                  </ol>
                </CardContent>
              </Card>

              {/* Tips */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Target className="mr-2 h-5 w-5" />
                    Tips for Success
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {exerciseInfo.tips.map((tip: string, index: number) => (
                      <li key={index} className="flex items-start space-x-2">
                        <CheckCircle className="h-4 w-4 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm">{tip}</span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>

              {/* Safety Notice */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center text-amber-600">
                    <AlertCircle className="mr-2 h-5 w-5" />
                    Safety First
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2 text-sm">
                    <li>• Stop immediately if you feel pain</li>
                    <li>• Work within your comfortable range</li>
                    <li>• Stay hydrated during exercise</li>
                    <li>• Consult your doctor if unsure</li>
                  </ul>
                </CardContent>
              </Card>

              {/* Session Control */}
              {isSessionActive && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Clock className="mr-2 h-5 w-5" />
                      Session Control
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Button 
                      onClick={endSession}
                      variant="destructive"
                      className="w-full"
                    >
                      End Session
                    </Button>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  )
}
