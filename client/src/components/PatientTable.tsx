'use client'

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useToast } from '@/components/ui/use-toast'
import { 
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { 
  Users, 
  Search, 
  Activity, 
  Calendar,
  Eye,
  TrendingUp,
  User
} from 'lucide-react'
import Link from 'next/link'
import { api } from '@/lib/api'

interface Patient {
  id: number
  name: string
  email: string
  points: number
  streak: number
  latest_session: any
  total_sessions: number
  progress_percentage: number
}

interface PatientTableProps {
  onPatientSelect?: (patientId: number) => void
  refreshToken?: number
}

export const PatientTable: React.FC<PatientTableProps> = ({ onPatientSelect, refreshToken }) => {
  const [patients, setPatients] = useState<Patient[]>([])
  const [filteredPatients, setFilteredPatients] = useState<Patient[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [isLoading, setIsLoading] = useState(true)
  const { toast } = useToast()

  useEffect(() => {
    loadPatients()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshToken])

  useEffect(() => {
    const filtered = patients.filter(patient =>
      patient.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      patient.email.toLowerCase().includes(searchTerm.toLowerCase())
    )
    setFilteredPatients(filtered)
  }, [patients, searchTerm])

  const loadPatients = async () => {
    try {
      const response = await api.get('/doctor/patients')
      setPatients(response.data.patients || [])
    } catch (error: any) {
      toast({
        title: 'Error',
        description: 'Failed to load patients',
        variant: 'destructive'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const getProgressColor = (percentage: number) => {
    if (percentage >= 80) return 'text-green-600'
    if (percentage >= 60) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getProgressBadge = (percentage: number) => {
    if (percentage >= 80) return 'default'
    if (percentage >= 60) return 'secondary'
    return 'destructive'
  }

  const formatLastActive = (session: any) => {
    if (!session) return 'Never'
    
    const date = new Date(session.created_at)
    const now = new Date()
    const diffInHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))
    
    if (diffInHours < 24) {
      return 'Today'
    } else if (diffInHours < 48) {
      return 'Yesterday'
    } else {
      const days = Math.floor(diffInHours / 24)
      return `${days} day${days > 1 ? 's' : ''} ago`
    }
  }

  if (isLoading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-8">
          <div className="spinner w-6 h-6"></div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Users className="mr-2 h-5 w-5" />
          My Patients
        </CardTitle>
        <CardDescription>
          Monitor your patients' progress and engagement
        </CardDescription>
      </CardHeader>
      <CardContent>
        {/* Search */}
        <div className="flex items-center space-x-2 mb-6">
          <div className="relative flex-1">
            <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search patients..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-8"
            />
          </div>
        </div>

        {/* Patients Table */}
        {filteredPatients.length > 0 ? (
          <div className="rounded-md border">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Patient</TableHead>
                  <TableHead>Progress</TableHead>
                  <TableHead>Sessions</TableHead>
                  <TableHead>Last Active</TableHead>
                  <TableHead>Engagement</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredPatients.map((patient) => (
                  <TableRow key={patient.id} className="cursor-pointer hover:bg-muted/50">
                    <TableCell>
                      <div className="flex items-center space-x-3">
                        <div className="bg-primary/10 p-2 rounded-full">
                          <User className="h-4 w-4 text-primary" />
                        </div>
                        <div>
                          <p className="font-medium">{patient.name}</p>
                          <p className="text-sm text-muted-foreground">{patient.email}</p>
                        </div>
                      </div>
                    </TableCell>
                    
                    <TableCell>
                      <div className="space-y-1">
                        <Badge variant={getProgressBadge(patient.progress_percentage)}>
                          {patient.progress_percentage.toFixed(0)}%
                        </Badge>
                        <div className="text-xs text-muted-foreground">
                          {patient.points} points
                        </div>
                      </div>
                    </TableCell>
                    
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <Activity className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">{patient.total_sessions}</span>
                      </div>
                    </TableCell>
                    
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">{formatLastActive(patient.latest_session)}</span>
                      </div>
                    </TableCell>
                    
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <Badge variant="outline" className="flex items-center space-x-1">
                          <span>🔥</span>
                          <span>{patient.streak}</span>
                        </Badge>
                      </div>
                    </TableCell>
                    
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end space-x-2">
                        <Link href={`/doctor/${patient.id}`}>
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4 mr-1" />
                            View
                          </Button>
                        </Link>
                        {onPatientSelect && (
                          <Button 
                            variant="default" 
                            size="sm"
                            onClick={() => onPatientSelect(patient.id)}
                          >
                            <TrendingUp className="h-4 w-4 mr-1" />
                            Monitor
                          </Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        ) : (
          <div className="text-center py-8">
            <Users className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
              {searchTerm ? 'No patients found' : 'No patients assigned'}
            </h3>
            <p className="text-gray-600 dark:text-gray-300">
              {searchTerm 
                ? 'Try adjusting your search terms' 
                : 'Patients will appear here when you create therapy plans for them'
              }
            </p>
          </div>
        )}

        {/* Summary Stats */}
        {filteredPatients.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6 pt-6 border-t">
            <div className="text-center">
              <div className="text-2xl font-bold text-primary">
                {filteredPatients.length}
              </div>
              <p className="text-sm text-muted-foreground">Total Patients</p>
            </div>
            
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {filteredPatients.filter(p => p.latest_session && 
                  new Date(p.latest_session.created_at) > new Date(Date.now() - 24 * 60 * 60 * 1000)
                ).length}
              </div>
              <p className="text-sm text-muted-foreground">Active Today</p>
            </div>
            
            <div className="text-center">
              <div className="text-2xl font-bold text-yellow-600">
                {Math.round(
                  filteredPatients.reduce((sum, p) => sum + p.progress_percentage, 0) / 
                  filteredPatients.length
                )}%
              </div>
              <p className="text-sm text-muted-foreground">Avg Progress</p>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

