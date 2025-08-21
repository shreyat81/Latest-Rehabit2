'use client'

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Button } from '@/components/ui/button'
import { useToast } from '@/components/ui/use-toast'
import { 
  Trophy, 
  Star, 
  Flame, 
  Target, 
  Crown, 
  Medal,
  Heart,
  Zap
} from 'lucide-react'
import { api } from '@/lib/api'

interface Achievement {
  id: number
  name: string
  description: string
  points_required: number
  badge_color: 'bronze' | 'silver' | 'gold'
  icon: string
}

interface UserAchievement {
  id: number
  achievement_id: number
  earned_at: string
  achievement: Achievement
}

interface Reward {
  id: number
  delta_points: number
  reason: string
  timestamp: string
}

interface RewardsData {
  total_points: number
  current_streak: number
  rewards: Reward[]
  earned_achievements: UserAchievement[]
  all_achievements: Achievement[]
  next_achievement: Achievement | null
}

interface RewardsDisplayProps {
  patientId: number
}

export const RewardsDisplay: React.FC<RewardsDisplayProps> = ({ patientId }) => {
  const [rewardsData, setRewardsData] = useState<RewardsData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const { toast } = useToast()

  useEffect(() => {
    loadRewardsData()
  }, [patientId])

  const loadRewardsData = async () => {
    try {
      const response = await api.get(`/patient/${patientId}/rewards`)
      setRewardsData(response.data)
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load rewards data',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const getIconComponent = (iconName: string) => {
    const icons: Record<string, React.ComponentType<any>> = {
      trophy: Trophy,
      star: Star,
      flame: Flame,
      target: Target,
      crown: Crown,
      medal: Medal,
      heart: Heart
    }
    return icons[iconName] || Trophy
  }

  const getBadgeStyles = (color: string) => {
    switch (color) {
      case 'gold':
        return 'bg-gradient-to-r from-yellow-400 to-yellow-600 text-yellow-900'
      case 'silver':
        return 'bg-gradient-to-r from-gray-300 to-gray-500 text-gray-900'
      case 'bronze':
        return 'bg-gradient-to-r from-orange-400 to-orange-600 text-orange-900'
      default:
        return 'bg-gray-200 text-gray-800'
    }
  }

  const calculateProgress = () => {
    if (!rewardsData?.next_achievement) return 100
    
    const current = rewardsData.total_points
    const target = rewardsData.next_achievement.points_required
    const lastAchievement = rewardsData.earned_achievements
      .sort((a, b) => b.achievement.points_required - a.achievement.points_required)[0]
    
    const base = lastAchievement ? lastAchievement.achievement.points_required : 0
    const progress = ((current - base) / (target - base)) * 100
    
    return Math.min(Math.max(progress, 0), 100)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="spinner w-6 h-6"></div>
      </div>
    )
  }

  if (!rewardsData) {
    return (
      <div className="text-center py-8">
        <Trophy className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
        <p className="text-muted-foreground">No rewards data available</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Points & Streak Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Points</CardTitle>
            <Star className="h-4 w-4 text-yellow-600" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-yellow-600">
              {rewardsData.total_points.toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground">
              Keep exercising to earn more!
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Current Streak</CardTitle>
            <Flame className="h-4 w-4 text-red-500 flame-animation" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-red-500">
              {rewardsData.current_streak}
            </div>
            <p className="text-xs text-muted-foreground">
              Day{rewardsData.current_streak !== 1 ? 's' : ''} in a row
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Next Achievement Progress */}
      {rewardsData.next_achievement && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <Target className="mr-2 h-5 w-5" />
              Next Achievement
            </CardTitle>
            <CardDescription>
              You're making great progress towards your next badge!
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center space-x-4">
                <div className={`p-3 rounded-full ${getBadgeStyles(rewardsData.next_achievement.badge_color)}`}>
                  {React.createElement(getIconComponent(rewardsData.next_achievement.icon), { 
                    className: "h-6 w-6" 
                  })}
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold">{rewardsData.next_achievement.name}</h3>
                  <p className="text-sm text-muted-foreground">
                    {rewardsData.next_achievement.description}
                  </p>
                </div>
              </div>
              
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Progress</span>
                  <span className="font-medium">
                    {rewardsData.total_points} / {rewardsData.next_achievement.points_required} points
                  </span>
                </div>
                <Progress value={calculateProgress()} className="h-2" />
                <p className="text-xs text-muted-foreground">
                  {rewardsData.next_achievement.points_required - rewardsData.total_points} points to go!
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Earned Achievements */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Trophy className="mr-2 h-5 w-5" />
            Your Achievements
          </CardTitle>
          <CardDescription>
            Badges you've earned on your recovery journey
          </CardDescription>
        </CardHeader>
        <CardContent>
          {rewardsData.earned_achievements.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {rewardsData.earned_achievements.map((userAchievement) => (
                <div
                  key={userAchievement.id}
                  className={`p-4 rounded-lg border-2 ${getBadgeStyles(userAchievement.achievement.badge_color)} achievement-glow`}
                >
                  <div className="flex items-center space-x-3">
                    <div className="p-2 bg-white/20 rounded-full">
                      {React.createElement(getIconComponent(userAchievement.achievement.icon), { 
                        className: "h-6 w-6" 
                      })}
                    </div>
                    <div className="flex-1">
                      <h3 className="font-semibold">{userAchievement.achievement.name}</h3>
                      <p className="text-xs opacity-90">
                        {userAchievement.achievement.description}
                      </p>
                      <p className="text-xs opacity-75 mt-1">
                        Earned {new Date(userAchievement.earned_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Trophy className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-medium">No achievements yet</h3>
              <p className="text-muted-foreground">
                Keep exercising to earn your first badge!
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* All Available Achievements */}
      <Card>
        <CardHeader>
          <CardTitle>All Achievements</CardTitle>
          <CardDescription>
            See what badges you can earn
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rewardsData.all_achievements.map((achievement) => {
              const isEarned = rewardsData.earned_achievements.some(
                ua => ua.achievement_id === achievement.id
              )
              
              return (
                <div
                  key={achievement.id}
                  className={`p-4 rounded-lg border ${
                    isEarned 
                      ? `${getBadgeStyles(achievement.badge_color)} border-transparent` 
                      : 'bg-muted border-border opacity-50'
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <div className={`p-2 rounded-full ${
                      isEarned ? 'bg-white/20' : 'bg-muted-foreground/20'
                    }`}>
                      {React.createElement(getIconComponent(achievement.icon), { 
                        className: "h-5 w-5" 
                      })}
                    </div>
                    <div className="flex-1">
                      <h3 className="font-medium">{achievement.name}</h3>
                      <p className="text-xs opacity-75">
                        {achievement.description}
                      </p>
                      <div className="flex items-center justify-between mt-2">
                        <Badge variant="outline" className="text-xs">
                          {achievement.points_required} points
                        </Badge>
                        {isEarned && (
                          <Badge variant="default" className="text-xs">
                            ✓ Earned
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </CardContent>
      </Card>

      {/* Recent Rewards */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Zap className="mr-2 h-5 w-5" />
            Recent Rewards
          </CardTitle>
          <CardDescription>
            Your latest point earnings
          </CardDescription>
        </CardHeader>
        <CardContent>
          {rewardsData.rewards.length > 0 ? (
            <div className="space-y-3">
              {rewardsData.rewards.slice(0, 10).map((reward) => (
                <div key={reward.id} className="flex items-center justify-between p-3 border rounded">
                  <div className="flex-1">
                    <p className="font-medium">{reward.reason}</p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(reward.timestamp).toLocaleDateString()} at{' '}
                      {new Date(reward.timestamp).toLocaleTimeString()}
                    </p>
                  </div>
                  <Badge variant="default" className="ml-4">
                    +{reward.delta_points} pts
                  </Badge>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Zap className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <p className="text-muted-foreground">No rewards earned yet</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
