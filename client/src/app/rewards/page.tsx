'use client'

import { useEffect, useState } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { Navigation } from '@/components/Navigation'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { RewardsDisplay } from '@/components/RewardsDisplay'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/use-toast'
import { 
  Trophy, 
  Star, 
  Flame, 
  Gift,
  Sparkles
} from 'lucide-react'

export default function RewardsPage() {
  const { user } = useAuth()
  const { toast } = useToast()
  const [showConfetti, setShowConfetti] = useState(false)

  useEffect(() => {
    // Check if we should show confetti for recent achievement
    const urlParams = new URLSearchParams(window.location.search)
    if (urlParams.get('celebrate') === 'true') {
      triggerConfetti()
      toast({
        title: '🎉 Achievement Unlocked!',
        description: 'You\'ve earned a new badge!',
        variant: 'success'
      })
    }
  }, [toast])

  const triggerConfetti = () => {
    setShowConfetti(true)
    const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffa726']
    const confettiCount = 100

    for (let i = 0; i < confettiCount; i++) {
      const confetti = document.createElement('div')
      confetti.className = 'confetti fixed w-2 h-2 pointer-events-none z-50'
      confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)]
      confetti.style.left = Math.random() * 100 + 'vw'
      confetti.style.animationDelay = Math.random() * 3 + 's'
      document.body.appendChild(confetti)

      setTimeout(() => confetti.remove(), 3000)
    }

    setTimeout(() => setShowConfetti(false), 3000)
  }

  return (
    <ProtectedRoute requiredRole="patient">
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navigation />
        
        <div className="container mx-auto px-4 py-8">
          {/* Header */}
          <div className="mb-8 text-center">
            <div className="flex items-center justify-center mb-4">
              <div className="p-3 bg-gradient-to-r from-yellow-400 to-orange-500 rounded-full">
                <Trophy className="h-8 w-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-yellow-600 to-orange-600 bg-clip-text text-transparent">
              Rewards & Achievements
            </h1>
            <p className="text-gray-600 dark:text-gray-300 mt-2">
              Celebrate your progress and unlock amazing badges on your recovery journey
            </p>
          </div>

          {/* Welcome Card */}
          <Card className="mb-8 bg-gradient-to-r from-blue-500 to-purple-600 text-white border-0">
            <CardHeader>
              <CardTitle className="flex items-center text-white">
                <Sparkles className="mr-2 h-6 w-6" />
                Keep Up the Great Work, {user?.name}!
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="text-center">
                  <div className="flex items-center justify-center mb-2">
                    <Star className="h-8 w-8" />
                  </div>
                  <div className="text-2xl font-bold">{user?.points || 0}</div>
                  <p className="text-blue-100">Total Points</p>
                </div>
                
                <div className="text-center">
                  <div className="flex items-center justify-center mb-2">
                    <Flame className="h-8 w-8 flame-animation" />
                  </div>
                  <div className="text-2xl font-bold">{user?.streak || 0}</div>
                  <p className="text-blue-100">Day Streak</p>
                </div>
                
                <div className="text-center">
                  <div className="flex items-center justify-center mb-2">
                    <Gift className="h-8 w-8" />
                  </div>
                  <div className="text-2xl font-bold">
                    {user?.points && user.points >= 1000 ? 
                      Math.floor(user.points / 1000) : 0
                    }
                  </div>
                  <p className="text-blue-100">Badges Earned</p>
                </div>
              </div>
              
              <div className="mt-6 p-4 bg-white/20 rounded-lg">
                <p className="text-center text-white/90">
                  🎯 Every exercise session brings you closer to your goals. 
                  Keep pushing forward - your dedication is paying off!
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Rewards Display Component */}
          {user?.id && <RewardsDisplay patientId={user.id} />}

          {/* Motivational Quote */}
          <Card className="mt-8 text-center">
            <CardContent className="py-8">
              <div className="max-w-2xl mx-auto">
                <blockquote className="text-xl font-medium text-gray-900 dark:text-white mb-4">
                  "The groundwork for all happiness is good health."
                </blockquote>
                <cite className="text-gray-600 dark:text-gray-300">— Leigh Hunt</cite>
              </div>
              
              <div className="mt-6 p-4 bg-gradient-to-r from-green-50 to-blue-50 dark:from-green-900/20 dark:to-blue-900/20 rounded-lg">
                <p className="text-sm text-gray-700 dark:text-gray-300">
                  💡 <strong>Pro Tip:</strong> Consistency beats perfection. 
                  Even a 5-minute session counts towards your progress!
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Social Sharing */}
          <Card className="mt-8">
            <CardHeader>
              <CardTitle className="text-center">Share Your Success</CardTitle>
              <CardDescription className="text-center">
                Inspire others with your progress
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-center">
                <div className="p-4 border rounded-lg">
                  <div className="text-2xl mb-2">🏆</div>
                  <p className="font-medium">Achievement Unlocked</p>
                  <p className="text-sm text-muted-foreground">Share your latest badge</p>
                </div>
                
                <div className="p-4 border rounded-lg">
                  <div className="text-2xl mb-2">📈</div>
                  <p className="font-medium">Progress Update</p>
                  <p className="text-sm text-muted-foreground">Show your improvement</p>
                </div>
                
                <div className="p-4 border rounded-lg">
                  <div className="text-2xl mb-2">🔥</div>
                  <p className="font-medium">Streak Milestone</p>
                  <p className="text-sm text-muted-foreground">Celebrate consistency</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </ProtectedRoute>
  )
}
