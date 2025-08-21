'use client'

import React, { useState, useEffect } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { useRouter } from 'next/navigation'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { Play, Loader2 } from 'lucide-react'
import { api } from '@/lib/api'

interface ExerciseModalProps {
  isOpen: boolean
  onClose: () => void
}

export const ExerciseModal: React.FC<ExerciseModalProps> = ({
  isOpen,
  onClose
}) => {
  const { user } = useAuth()
  const { toast } = useToast()
  const router = useRouter()
  const [exercises, setExercises] = useState<string[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [loadingExercises, setLoadingExercises] = useState(true)

  useEffect(() => {
    if (isOpen) {
      loadExercises()
    }
  }, [isOpen])

  const loadExercises = async () => {
    try {
      setLoadingExercises(true)
      const response = await api.get('/get_exercises')
      setExercises(response.data.exercises || [])
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load exercises',
        variant: 'destructive'
      })
    } finally {
      setLoadingExercises(false)
    }
  }

  const startExercise = async (exerciseName: string) => {
    if (!user) return

    setIsLoading(true)
    try {
      const response = await api.get(`/start_camera/${user.id}/${exerciseName}`)
      
      if (response.data.status === 'success') {
        toast({
          title: 'Exercise Started',
          description: `Starting ${exerciseName} session`,
          variant: 'success'
        })
        
        // Navigate to exercise page
        router.push(`/exercise/${encodeURIComponent(exerciseName)}`)
        onClose()
      } else {
        throw new Error(response.data.message || 'Failed to start exercise')
      }
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.message || 'Failed to start exercise session',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const exerciseDescriptions: Record<string, string> = {
    'Arm Raises': 'Strengthen shoulder and arm muscles with controlled movements',
    'Squats': 'Build leg strength and improve lower body mobility',
    'Lunges': 'Enhance balance, coordination, and leg strength',
    'Shoulder Rolls': 'Improve shoulder flexibility and reduce tension',
    'Leg Extensions': 'Target quadriceps muscles for knee stability',
    'Bicep Curls': 'Strengthen arm muscles and improve grip strength',
    'Push-up': 'Full body exercise focusing on chest, arms, and core',
    'Plank': 'Core strengthening exercise for stability and posture',
    'Jumping Jacks': 'Cardiovascular exercise with full body movement'
  }

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle className="flex items-center">
            <Play className="mr-2 h-5 w-5" />
            Start Exercise Session
          </DialogTitle>
          <DialogDescription>
            Choose an exercise to begin your therapy session with real-time AI guidance.
          </DialogDescription>
        </DialogHeader>

        <div className="grid gap-4 py-4">
          {loadingExercises ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-6 w-6 animate-spin" />
              <span className="ml-2">Loading exercises...</span>
            </div>
          ) : exercises.length > 0 ? (
            <div className="space-y-3 max-h-80 overflow-y-auto custom-scrollbar">
              {exercises.map((exercise) => (
                <div
                  key={exercise}
                  className="border rounded-lg p-4 hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className="font-medium">{exercise}</h4>
                      <p className="text-sm text-muted-foreground mt-1">
                        {exerciseDescriptions[exercise] || 'Therapeutic exercise with AI guidance'}
                      </p>
                    </div>
                    <Button
                      onClick={() => startExercise(exercise)}
                      disabled={isLoading}
                      size="sm"
                      className="ml-4"
                    >
                      {isLoading ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        <Play className="h-4 w-4" />
                      )}
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-muted-foreground">No exercises available</p>
            </div>
          )}
        </div>

        <div className="bg-muted/50 rounded-lg p-4">
          <h4 className="font-medium mb-2">Before You Start:</h4>
          <ul className="text-sm text-muted-foreground space-y-1">
            <li>• Ensure you have adequate space to move</li>
            <li>• Position yourself fully in the camera view</li>
            <li>• Follow the AI guidance for proper form</li>
            <li>• Stop if you experience pain or discomfort</li>
          </ul>
        </div>
      </DialogContent>
    </Dialog>
  )
}
