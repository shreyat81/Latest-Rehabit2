# Overview

Rehabit is an AI-powered physical therapy platform that combines real-time pose detection with gamified rehabilitation experiences. The system provides dual dashboard functionality for both patients and healthcare providers, using MediaPipe and OpenCV for computer vision analysis to deliver instant exercise feedback and progress tracking.

The platform enables patients to perform guided exercises with real-time form analysis while allowing doctors to monitor progress, create customized therapy plans, and track patient outcomes through comprehensive analytics.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Next.js 14 with App Router and TypeScript for type safety
- **Styling**: Tailwind CSS with Radix UI component library for consistent design
- **State Management**: React Context API for global state (AuthContext, WebSocketContext, ThemeContext)
- **Routing**: Next.js file-based routing with protected routes for role-based access
- **Real-time Updates**: WebSocket integration for live session monitoring and notifications

## Backend Architecture
- **Framework**: Python 3.10 with Flask for REST API endpoints
- **Database**: SQLAlchemy ORM with SQLite for development (designed to scale to PostgreSQL)
- **Authentication**: JWT token-based authentication with role-based authorization
- **Real-time Communication**: Flask-SocketIO for WebSocket connections
- **Computer Vision**: MediaPipe and OpenCV for real-time pose detection and exercise analysis

## Data Models
- **User**: Stores patient and doctor profiles with authentication, points, and streak data
- **ExerciseSession**: Tracks individual workout sessions with accuracy scores and repetition counts
- **TherapyPlan**: Doctor-created treatment plans with target exercises and patient assignments
- **RewardHistory**: Gamification system tracking points earned and achievement milestones
- **Achievement**: Badge system with bronze, silver, and gold tiers based on performance metrics

## Computer Vision System
- **Pose Detection**: MediaPipe Pose solution for real-time body landmark detection
- **Exercise Analysis**: Angle calculation between body joints to assess exercise form
- **Accuracy Scoring**: Comparison against reference exercise datasets for performance feedback
- **Real-time Processing**: Live video feed analysis with instant feedback delivery

## Gamification Features
- **Points System**: Accuracy-based scoring with bonus multipliers for streaks
- **Achievement Badges**: Tiered reward system (Bronze/Silver/Gold) for milestones
- **Daily Streaks**: Consecutive day tracking with flame icon rewards
- **Progress Visualization**: Charts and analytics for motivation and goal tracking

# External Dependencies

## Computer Vision Libraries
- **MediaPipe**: Google's machine learning framework for pose detection and body landmark extraction
- **OpenCV**: Computer vision library for video processing and image manipulation
- **NumPy/Pandas**: Data processing libraries for exercise dataset analysis and mathematical calculations

## Frontend Dependencies
- **Radix UI**: Accessible component primitives for dialog, select, and form components
- **Lucide React**: Icon library for consistent UI iconography
- **Next Themes**: Theme provider for dark/light mode switching
- **Axios**: HTTP client for API communication with request/response interceptors

## Backend Dependencies
- **Flask-CORS**: Cross-origin resource sharing for frontend-backend communication
- **Flask-SocketIO**: WebSocket implementation for real-time bidirectional communication
- **Werkzeug**: Password hashing utilities for secure authentication
- **PyJWT**: JSON Web Token implementation for stateless authentication

## Development Tools
- **Class Variance Authority**: Utility for managing component variants in Tailwind CSS
- **Tailwind Merge**: Utility for merging Tailwind CSS classes without conflicts

## Database Considerations
The application currently uses SQLite for development but is architected with SQLAlchemy ORM to support easy migration to PostgreSQL or other production databases. The schema includes proper foreign key relationships and indexing for scalability.