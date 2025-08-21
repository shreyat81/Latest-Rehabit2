import React from 'react'
import Link from 'next/link'
import { useRouter } from 'next/router'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useTheme } from '@/context/ThemeContext'
import { Moon, Sun, Bell, LogOut, User, Activity } from 'lucide-react'

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth()
  const { theme, toggleTheme } = useTheme()
  const router = useRouter()

  const handleLogout = () => {
    logout()
    router.push('/')
  }

  return (
    <nav className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-16 items-center px-4">
        <div className="flex items-center space-x-4">
          <Link href="/" className="flex items-center space-x-2">
            <Activity className="h-6 w-6 text-primary" />
            <span className="font-bold text-xl">Rehabit</span>
          </Link>
        </div>

        <div className="ml-auto flex items-center space-x-4">
          {user && (
            <>
              <div className="flex items-center space-x-2">
                <Badge variant="secondary" className="flex items-center space-x-1">
                  <span>🔥</span>
                  <span>{user.streak}</span>
                </Badge>
                <Badge variant="outline" className="flex items-center space-x-1">
                  <span>⭐</span>
                  <span>{user.points}</span>
                </Badge>
              </div>

              <Button variant="ghost" size="icon">
                <Bell className="h-4 w-4" />
              </Button>

              <div className="flex items-center space-x-2">
                <Button
                  variant="ghost"
                  className="flex items-center space-x-2"
                  asChild
                >
                  <Link 
                    href={user.role === 'patient' ? '/patient-dashboard' : '/doctor'}
                  >
                    <User className="h-4 w-4" />
                    <span>{user.name}</span>
                  </Link>
                </Button>
                
                <Badge variant="outline">
                  {user.role}
                </Badge>
              </div>

              <Button
                variant="ghost"
                size="icon"
                onClick={handleLogout}
                title="Logout"
              >
                <LogOut className="h-4 w-4" />
              </Button>
            </>
          )}

          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            title="Toggle theme"
          >
            {theme === 'dark' ? (
              <Sun className="h-4 w-4" />
            ) : (
              <Moon# thoughts
I need to create a complete AI-powered physical therapy platform with Next.js frontend and Flask backend. The user has provided a detailed specification and an existing exercise model code. I'll need to:

1. Create a Flask backend with the specified API endpoints, database models, and MediaPipe integration
2. Build a Next.js frontend with TypeScript, Tailwind CSS, and Radix UI
3. Implement user authentication with role-based access (Patient/Doctor)
4. Create patient and doctor dashboards with their respective features
5. Integrate the provided exercise model for pose detection and analysis
6. Add gamification features with points, streaks, and achievements
7. Implement WebSocket support for real-time updates

The existing app.py file shows the MediaPipe integration for pose detection, so I'll incorporate that into the complete Flask application structure.

# useful_guidelines_from_blueprints
- Use DatabaseStorage for session storage with PostgreSQL
- Implement proper authentication with isAuthenticated middleware
- Handle unauthorized errors at both page and endpoint levels
- Use WebSocket server on distinct path `/ws` to avoid conflicts with Vite HMR
- Connect to WebSocket using correct protocol and path on client side
- Follow Drizzle ORM patterns for database models and relations

# directory_structure
```json
[
    {"path": "server/app.py", "status": "new"},
    {"path": "server/models.py", "status": "new"},
    {"path": "server/auth.py", "status": "new"},
    {"path": "server/routes.py", "status": "new"},
    {"path": "server/pose_detection.py", "status": "new"},
    {"path": "server/websocket_handler.py", "status": "new"},
    {"path": "server/database.py", "status": "new"},
    {"path": "server/seed_data.py", "status": "new"},
    {"path": "client/src/app/layout.tsx", "status": "new"},
    {"path": "client/src/app/page.tsx", "status": "new"},
    {"path": "client/src/app/login/page.tsx", "status": "new"},
    {"path": "client/src/app/register/page.tsx", "status": "new"},
    {"path": "client/src/app/patient-dashboard/page.tsx", "status": "new"},
    {"path": "client/src/app/doctor-dashboard/page.tsx", "status": "new"},
    {"path": "client/src/app/exercise/[name]/page.tsx", "status": "new"},
    {"path": "client/src/app/progress/page.tsx", "status": "new"},
    {"path": "client/src/app/rewards/page.tsx", "status": "new"},
    {"path": "client/src/app/doctor/[patientId]/page.tsx", "status": "new"},
    {"path": "client/src/components/ui/button.tsx", "status": "new"},
    {"path": "client/src/components/ui/card.tsx", "status": "new"},
    {"path": "client/src/components/ui/input.tsx", "status": "new"},
    {"path": "client/src/components/ui/toast.tsx", "status": "new"},
    {"path": "client/src/components/ui/toaster.tsx", "status": "new"},
    {"path": "client/src/components/ui/use-toast.ts", "status": "new"},
    {"path": "client/src/components/Navigation.tsx", "status": "new"},
    {"path": "client/src/components/ProtectedRoute.tsx", "status": "new"},
    {"path": "client/src/components/ExerciseModal.tsx", "status": "new"},
    {"path": "client/src/components/VideoFeed.tsx", "status": "new"},
    {"path": "client/src/components/ProgressChart.tsx", "status": "new"},
    {"path": "client/src/components/RewardsDisplay.tsx", "status": "new"},
    {"path": "client/src/components/PatientTable.tsx", "status": "new"},
    {"path": "client/src/components/ThemeProvider.tsx", "status": "new"},
    {"path": "client/src/contexts/AuthContext.tsx", "status": "new"},
    {"path": "client/src/contexts/WebSocketContext.tsx", "status": "new"},
    {"path": "client/src/lib/api.ts", "status": "new"},
    {"path": "client/src/lib/utils.ts", "status": "new"},
    {"path": "client/src/types/index.ts", "status": "new"},
    {"path": "client/tailwind.config.js", "status": "new"},
    {"path": "client/next.config.js", "status": "new"},
    {"path": "client/tsconfig.json", "status": "new"},
    {"path": "README.md", "status": "new"}
]
