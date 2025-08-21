# Rehabit - AI-Powered Physical Therapy Platform

## Overview

Rehabit is a revolutionary AI-powered physical therapy platform that combines real-time pose detection with gamified rehabilitation experiences. Using MediaPipe and OpenCV for computer vision, the platform provides instant feedback on exercise form while motivating patients through points, streaks, and achievement systems.

## Features

### 🏥 **Dual Dashboard System**
- **Patient Dashboard**: Exercise tracking, progress visualization, and gamification
- **Doctor Dashboard**: Patient management, therapy plan creation, and progress monitoring

### 🎯 **AI-Powered Pose Detection**
- Real-time exercise form analysis using MediaPipe
- Instant accuracy scoring and feedback
- Support for multiple exercise types (squats, arm raises, lunges, etc.)

### 🎮 **Gamification System**
- Points earned based on exercise accuracy
- Daily login streaks with bonus rewards
- Achievement badges (Bronze, Silver, Gold)
- Progress tracking and milestone celebrations

### 👨‍⚕️ **Doctor Tools**
- Patient progress monitoring
- Custom therapy plan creation
- Real-time session monitoring
- Detailed analytics and reports

### 🔄 **Real-Time Communication**
- WebSocket integration for live updates
- Instant notifications for session completion
- Real-time therapy plan updates

## Tech Stack

### Frontend
- **Next.js 14** with App Router
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **Radix UI** for component library
- **React Context** for state management

### Backend
- **Python 3.10** with Flask
- **SQLAlchemy ORM** with SQLite
- **Flask-SocketIO** for WebSocket support
- **JWT** for authentication

### Computer Vision
- **MediaPipe Pose** for pose detection
- **OpenCV** for video processing
- **NumPy** for angle calculations
- **Pandas** for data management

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn
- Camera/webcam for pose detection

### Backend Setup

1. Navigate to the server directory:
```bash
cd server
