export interface User {
  id: number
  name: string
  email: string
  role: 'patient' | 'doctor'
  points: number
  streak: number
  last_login: string
  created_at: string
}

export interface ExerciseSession {
  id: number
  patient_id: number
  exercise_name: string
  start_time: string
  end_time: string | null
  reps: number
  accuracy_score: number
  notes: string | null
  created_at: string
}

export interface TherapyPlan {
  id: number
  doctor_id: number
  patient_id: number
  title: string
  description: string
  target_exercises: string[]
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface RewardHistory {
  id: number
  patient_id: number
  delta_points: number
  reason: string
  timestamp: string
}

export interface Achievement {
  id: number
  name: string
  description: string
  points_required: number
  badge_color: 'bronze' | 'silver' | 'gold'
  icon: string
}

export interface UserAchievement {
  id: number
  user_id: number
  achievement_id: number
  earned_at: string
  achievement?: Achievement
}

export interface DashboardData {
  patient: User
  recent_sessions: ExerciseSession[]
  therapy_plans: TherapyPlan[]
  today_sessions: ExerciseSession[]
  stats: {
    total_sessions: number
    average_accuracy: number
    today_completed: number
  }
}

export interface ProgressData {
  daily_progress: Array<{
    date: string
    sessions: number
    average_accuracy: number
    unique_exercises: number
  }>
  total_sessions: number
  average_accuracy: number
}

export interface RewardsData {
  total_points: number
  current_streak: number
  rewards: RewardHistory[]
  earned_achievements: Array<UserAchievement & { achievement: Achievement }>
  all_achievements: Achievement[]
  next_achievement: Achievement | null
}

export interface FeedbackData {
  accuracy: number
  feedback: string
  timestamp: string
  angles?: Record<string, number>
}

export interface WebSocketMessage {
  event: string
  data: any
}

export interface PatientData {
  id: number
  name: string
  email: string
  points: number
  streak: number
  latest_session: ExerciseSession | null
  total_sessions: number
  progress_percentage: number
}

export interface ExerciseData {
  name: string
  description: string
  instructions: string[]
  target_muscles: string[]
  difficulty: 'easy' | 'medium' | 'hard'
  duration_minutes: number
}

export interface SessionStats {
  session_id: number
  duration: number
  reps_completed: number
  average_accuracy: number
  calories_burned?: number
  feedback_summary: string
}

export type NotificationType = 'success' | 'error' | 'warning' | 'info'

export interface Notification {
  id: string
  type: NotificationType
  title: string
  message: string
  timestamp: string
  read: boolean
}
