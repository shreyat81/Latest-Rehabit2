'use client'

import React, { createContext, useContext, useEffect, useState } from 'react'
import { useAuth } from './AuthContext'
import { useToast } from '@/components/ui/use-toast'
import { io, Socket } from 'socket.io-client'

interface WebSocketContextType {
  socket: Socket | null
  isConnected: boolean
  emit: (event: string, data?: any) => void
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined)

export const useWebSocket = () => {
  const context = useContext(WebSocketContext)
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider')
  }
  return context
}

interface WebSocketProviderProps {
  children: React.ReactNode
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ children }) => {
  const [socket, setSocket] = useState<Socket | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const { user } = useAuth()
  const { toast } = useToast()

  useEffect(() => {
    if (user) {
      connectWebSocket()
    } else {
      disconnectWebSocket()
    }

    return () => {
      disconnectWebSocket()
    }
  }, [user])

  const connectWebSocket = () => {
    try {
      const base = process.env.NODE_ENV === 'production' 
        ? window.location.origin
        : 'http://localhost:8000'

      const s = io(base, {
        path: '/ws',
        transports: ['websocket'],
        autoConnect: true,
        withCredentials: false,
      })

      s.on('connect', () => {
        setIsConnected(true)
        if (user) {
          s.emit('join_room', { room: `${user.role}_${user.id}` })
        }
      })

      s.on('disconnect', () => {
        setIsConnected(false)
      })

      // Relay server-emitted events to UI toasts
      s.on('session_started', (data) => handleWebSocketMessage({ event: 'session_started', data }))
      s.on('session_completed', (data) => handleWebSocketMessage({ event: 'session_completed', data }))
      s.on('therapy_plan_updated', (data) => handleWebSocketMessage({ event: 'therapy_plan_updated', data }))
      s.on('achievement_unlocked', (data) => handleWebSocketMessage({ event: 'achievement_unlocked', data }))
      s.on('patient_session_started', (data) => handleWebSocketMessage({ event: 'patient_session_started', data }))
      s.on('patient_session_completed', (data) => handleWebSocketMessage({ event: 'patient_session_completed', data }))

      setSocket(s)
    } catch (error) {
      console.error('Failed to connect WebSocket:', error)
    }
  }

  const disconnectWebSocket = () => {
    if (socket) {
      socket.disconnect()
      setSocket(null)
      setIsConnected(false)
    }
  }

  const emit = (event: string, data?: any) => {
    if (socket && isConnected) {
      socket.emit(event, data)
    }
  }

  const handleWebSocketMessage = (message: any) => {
    switch (message.event) {
      case 'session_started':
        toast({
          title: 'Session Started',
          description: `Exercise session for ${message.data.exercise_name} has begun`,
          variant: 'success'
        })
        break

      case 'session_completed':
        toast({
          title: 'Session Completed',
          description: 'Exercise session finished successfully!',
          variant: 'success'
        })
        break

      case 'therapy_plan_updated':
        if (user?.role === 'patient') {
          toast({
            title: 'Therapy Plan Updated',
            description: 'Your doctor has updated your therapy plan',
          })
        }
        break

      case 'achievement_unlocked':
        if (user?.role === 'patient') {
          toast({
            title: '🎉 Achievement Unlocked!',
            description: 'You\'ve earned a new badge!',
            variant: 'success'
          })
          // Trigger confetti effect
          triggerConfetti()
        }
        break

      case 'patient_session_started':
        if (user?.role === 'doctor') {
          toast({
            title: 'Patient Active',
            description: `Patient started ${message.data.exercise_name} exercise`,
          })
        }
        break

      case 'patient_session_completed':
        if (user?.role === 'doctor') {
          toast({
            title: 'Session Completed',
            description: 'Patient finished their exercise session',
            variant: 'success'
          })
        }
        break

      default:
        console.log('Unhandled WebSocket message:', message)
    }
  }

  const triggerConfetti = () => {
    const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffa726']
    const confettiCount = 50

    for (let i = 0; i < confettiCount; i++) {
      const confetti = document.createElement('div')
      confetti.className = 'confetti fixed w-2 h-2 pointer-events-none z-50'
      confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)]
      confetti.style.left = Math.random() * 100 + 'vw'
      confetti.style.animationDelay = Math.random() * 3 + 's'
      document.body.appendChild(confetti)

      setTimeout(() => confetti.remove(), 3000)
    }
  }

  const value: WebSocketContextType = {
    socket,
    isConnected,
    emit
  }

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  )
}
