'use client'

import React, { useState, useEffect, useRef } from 'react'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { useToast } from '@/components/ui/use-toast'
import { 
  Play, 
  Pause, 
  Square, 
  Camera, 
  CameraOff,
  Activity,
  Target
} from 'lucide-react'
import { api } from '@/lib/api'

interface VideoFeedProps {
  exerciseName: string
  patientId: number
  onSessionEnd?: (data: any) => void
}

interface FeedbackData {
  accuracy: number
  feedback: string
  timestamp: string
}

export const VideoFeed: React.FC<VideoFeedProps> = ({
  exerciseName,
  patientId,
  onSessionEnd
}) => {
  const { socket } = useWebSocket()
  const { toast } = useToast()
  const [isActive, setIsActive] = useState(false)
  const [isPaused, setIsPaused] = useState(false)
  const [feedback, setFeedback] = useState<FeedbackData>({
    accuracy: 0,
    feedback: 'Initializing...',
    timestamp: ''
  })
  const [sessionStartTime] = useState(new Date())
  const [repCount, setRepCount] = useState(0)
  const [accuracyHistory, setAccuracyHistory] = useState<number[]>([])
  const videoRef = useRef<HTMLImageElement>(null)

  useEffect(() => {
    if (socket) {
      // Listen for real-time feedback
      socket.on('exercise_feedback', handleExerciseFeedback)
      socket.on('session_completed', handleSessionCompleted)
      
      return () => {
        socket.off('exercise_feedback')
        socket.off('session_completed')
      }
    }
  }, [socket])

  useEffect(() => {
    if (isActive && !isPaused && videoRef.current) {
      const interval = setInterval(() => {
        if (videoRef.current) {
          videoRef.current.src = `/api/video_feed?${Date.now()}`
        }
      }, 100) // Refresh every 100ms for smooth video

      return () => clearInterval(interval)
    }
  }, [isActive, isPaused])

  useEffect(() => {
    // Auto-start when component mounts
    startSession()
  }, [])

  const handleExerciseFeedback = (data: any) => {
    if (data.patient_id === patientId) {
      setFeedback({
        accuracy: data.accuracy,
        feedback: data.feedback,
        timestamp: data.timestamp
      })
      
      // Track accuracy history
      setAccuracyHistory(prev => [...prev.slice(-19), data.accuracy])
      
      // Count reps based on good form
      if (data.accuracy > 70 && feedback.accuracy <= 70) {
        setRepCount(prev => prev + 1)
      }
    }
  }

  const handleSessionCompleted = (data: any) => {
    if (data.patient_id === patientId) {
      setIsActive(false)
      onSessionEnd?.(data)
    }
  }

  const startSession = async () => {
    try {
      const response = await api.get(`/start_camera/${patientId}/${exerciseName}`)
      
      if (response.data.status === 'success') {
        setIsActive(true)
        setIsPaused(false)
        toast({
          title: 'Session Started',
          description: 'Camera activated. Begin your exercise!',
          variant: 'success'
        })
      } else {
        throw new Error(response.data.message)
      }
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.message || 'Failed to start camera',
        variant: 'destructive'
      })
    }
  }

  const pauseSession = async () => {
    try {
      await api.post('/pause_camera')
      setIsPaused(!isPaused)
      toast({
        title: isPaused ? 'Session Resumed' : 'Session Paused',
        description: isPaused ? 'Continue your exercise' : 'Session paused'
      })
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to pause session',
        variant: 'destructive'
      })
    }
  }

  const stopSession = async () => {
    try {
      const response = await api.get('/stop_camera')
      
      if (response.data.status === 'success') {
        setIsActive(false)
        
        // Submit session data
        await submitSession()
        
        toast({
          title: 'Session Ended',
          description: 'Great work! Session data saved.',
          variant: 'success'
        })
      }
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to stop session',
        variant: 'destructive'
      })
    }
  }

  const submitSession = async () => {
    try {
      const averageAccuracy = accuracyHistory.length > 0 
        ? accuracyHistory.reduce((sum, acc) => sum + acc, 0) / accuracyHistory.length
        : 0

      await api.post('/session/submit', {
        patient_id: patientId,
        exercise_name: exerciseName,
        start_time: sessionStartTime.toISOString(),
        reps: repCount,
        accuracy_score: averageAccuracy
      })
    } catch (error: any) {
      console.error('Failed to submit session:', error)
    }
  }

  const getAccuracyColor = (accuracy: number) => {
    if (accuracy >= 80) return 'text-green-600'
    if (accuracy >= 60) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getAccuracyBadgeVariant = (accuracy: number) => {
    if (accuracy >= 80) return 'default'
    if (accuracy >= 60) return 'secondary'
    return 'destructive'
  }

  return (
    <div className="space-y-6">
      {/* Video Feed */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <div className="flex items-center">
              <Camera className="mr-2 h-5 w-5" />
              Live Exercise Feed
            </div>
            <Badge variant={isActive ? 'default' : 'secondary'}>
              {isActive ? (isPaused ? 'Paused' : 'Active') : 'Inactive'}
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
            {isActive ? (
              <img
                ref={videoRef}
                src="/api/video_feed"
                alt="Exercise video feed"
                className="w-full h-full object-cover video-feed"
                onError={() => {
                  console.error('Video feed error')
                }}
              />
            ) : (
              <div className="flex items-center justify-center h-full text-white">
                <div className="text-center">
                  <CameraOff className="mx-auto h-12 w-12 mb-4 opacity-50" />
                  <p>Camera not active</p>
                  <p className="text-sm opacity-75">Click start to begin</p>
                </div>
              </div>
            )}
            
            {/* Overlay with feedback */}
            {isActive && (
              <div className="absolute top-4 left-4 right-4">
                <div className="bg-black/70 text-white p-3 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium">Form Analysis</span>
                    <Badge 
                      variant={getAccuracyBadgeVariant(feedback.accuracy)}
                      className="text-xs"
                    >
                      {feedback.accuracy.toFixed(1)}%
                    </Badge>
                  </div>
                  <p className="text-sm">{feedback.feedback}</p>
                </div>
              </div>
            )}
          </div>

          {/* Controls */}
          <div className="flex items-center justify-center space-x-4 mt-4">
            {!isActive ? (
              <Button onClick={startSession} className="flex items-center">
                <Play className="mr-2 h-4 w-4" />
                Start Session
              </Button>
            ) : (
              <>
                <Button 
                  onClick={pauseSession} 
                  variant="outline"
                  className="flex items-center"
                >
                  {isPaused ? (
                    <>
                      <Play className="mr-2 h-4 w-4" />
                      Resume
                    </>
                  ) : (
                    <>
                      <Pause className="mr-2 h-4 w-4" />
                      Pause
                    </>
                  )}
                </Button>
                
                <Button 
                  onClick={stopSession}
                  variant="destructive"
                  className="flex items-center"
                >
                  <Square className="mr-2 h-4 w-4" />
                  End Session
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Session Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Current Accuracy</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${getAccuracyColor(feedback.accuracy)}`}>
              {feedback.accuracy.toFixed(1)}%
            </div>
            <Progress value={feedback.accuracy} className="mt-2" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Reps Completed</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{repCount}</div>
            <p className="text-xs text-muted-foreground">Good form reps</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Session Time</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.floor((Date.now() - sessionStartTime.getTime()) / 60000)}m
            </div>
            <p className="text-xs text-muted-foreground">Active time</p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
