'use client'

import React from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { BarChart3, TrendingUp, Calendar, Target } from 'lucide-react'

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

interface ProgressChartProps {
  data: ProgressData
}

export const ProgressChart: React.FC<ProgressChartProps> = ({ data }) => {
  const { daily_progress, total_sessions, average_accuracy } = data

  // Get last 7 days of data
  const recentProgress = daily_progress.slice(-7)
  
  // Calculate trends
  const recentSessions = recentProgress.reduce((sum, day) => sum + day.sessions, 0)
  const recentAvgAccuracy = recentProgress.length > 0 
    ? recentProgress.reduce((sum, day) => sum + day.average_accuracy, 0) / recentProgress.length
    : 0

  // Calculate week-over-week changes
  const currentWeekSessions = recentProgress.slice(-7).reduce((sum, day) => sum + day.sessions, 0)
  const previousWeekSessions = daily_progress.slice(-14, -7).reduce((sum, day) => sum + day.sessions, 0)
  const sessionsTrend = previousWeekSessions > 0 
    ? ((currentWeekSessions - previousWeekSessions) / previousWeekSessions) * 100
    : 0

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  }

  const getAccuracyColor = (accuracy: number) => {
    if (accuracy >= 80) return 'bg-green-500'
    if (accuracy >= 60) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  const getTrendColor = (trend: number) => {
    if (trend > 0) return 'text-green-600'
    if (trend < 0) return 'text-red-600'
    return 'text-gray-600'
  }

  return (
    <div className="space-y-6">
      {/* Overview Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Sessions</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{total_sessions}</div>
            <p className="text-xs text-muted-foreground">
              {recentSessions} this week
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg. Accuracy</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{average_accuracy.toFixed(1)}%</div>
            <p className="text-xs text-muted-foreground">
              {recentAvgAccuracy.toFixed(1)}% this week
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Weekly Trend</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${getTrendColor(sessionsTrend)}`}>
              {sessionsTrend > 0 ? '+' : ''}{sessionsTrend.toFixed(1)}%
            </div>
            <p className="text-xs text-muted-foreground">vs last week</p>
          </CardContent>
        </Card>
      </div>

      {/* Daily Progress Chart */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Calendar className="mr-2 h-5 w-5" />
            Daily Progress (Last 30 Days)
          </CardTitle>
          <CardDescription>
            Your exercise sessions and accuracy over time
          </CardDescription>
        </CardHeader>
        <CardContent>
          {daily_progress.length > 0 ? (
            <div className="space-y-4">
              {/* Chart visualization */}
              <div className="grid grid-cols-7 gap-2 text-xs text-center text-muted-foreground">
                <div>Mon</div>
                <div>Tue</div>
                <div>Wed</div>
                <div>Thu</div>
                <div>Fri</div>
                <div>Sat</div>
                <div>Sun</div>
              </div>
              
              {/* Simplified heatmap-style chart */}
              <div className="grid grid-cols-7 gap-2">
                {recentProgress.map((day, index) => {
                  const intensity = Math.min(day.sessions / 3, 1) // Normalize to max 3 sessions
                  return (
                    <div
                      key={day.date}
                      className="aspect-square rounded border-2 border-border flex flex-col items-center justify-center text-xs relative group"
                      style={{
                        backgroundColor: day.sessions > 0 
                          ? `rgba(59, 130, 246, ${0.2 + intensity * 0.6})` 
                          : 'transparent'
                      }}
                    >
                      <div className="font-medium">{day.sessions}</div>
                      <div className="absolute bottom-0 left-0 right-0 opacity-0 group-hover:opacity-100 bg-black text-white text-xs p-1 rounded transition-opacity">
                        {formatDate(day.date)}<br/>
                        {day.sessions} sessions<br/>
                        {day.average_accuracy.toFixed(1)}% avg
                      </div>
                    </div>
                  )
                })}
              </div>

              {/* Recent sessions list */}
              <div className="space-y-2">
                <h4 className="font-medium">Recent Activity</h4>
                {recentProgress.filter(day => day.sessions > 0).slice(-5).map((day) => (
                  <div key={day.date} className="flex items-center justify-between p-2 border rounded">
                    <div>
                      <p className="font-medium">{formatDate(day.date)}</p>
                      <p className="text-sm text-muted-foreground">
                        {day.sessions} session{day.sessions > 1 ? 's' : ''}, {day.unique_exercises} exercise{day.unique_exercises > 1 ? 's' : ''}
                      </p>
                    </div>
                    <div className="text-right">
                      <Badge variant={day.average_accuracy >= 80 ? 'default' : 'secondary'}>
                        {day.average_accuracy.toFixed(1)}%
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <BarChart3 className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-medium">No progress data yet</h3>
              <p className="text-muted-foreground">
                Complete some exercise sessions to see your progress here
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Accuracy Trends */}
      <Card>
        <CardHeader>
          <CardTitle>Accuracy Trends</CardTitle>
          <CardDescription>
            How your form has improved over time
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentProgress.filter(day => day.sessions > 0).map((day) => (
              <div key={day.date} className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>{formatDate(day.date)}</span>
                  <span className="font-medium">{day.average_accuracy.toFixed(1)}%</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Progress value={day.average_accuracy} className="flex-1" />
                  <div className={`w-3 h-3 rounded-full ${getAccuracyColor(day.average_accuracy)}`} />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
