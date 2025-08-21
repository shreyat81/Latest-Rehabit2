from flask import Flask, request, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
import cv2
import os
from datetime import datetime, timedelta
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from pose_detection import PoseDetector, generate_frames
from models import db, User, ExerciseSession, TherapyPlan, RewardHistory
from auth import token_required
import json
import threading
import pandas as pd
import numpy as np
import typing
import pathlib

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'rehabit-secret-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rehabit.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
CORS(app, origins=["http://localhost:3000", "http://localhost:5000"])
socketio = SocketIO(app, cors_allowed_origins=["http://localhost:3000", "http://localhost:5000"])

# Initialize pose detector
pose_detector = PoseDetector()

# --- Exercise dataset + descriptions (used by frontend) ---
exercise_data: typing.Optional[pd.DataFrame] = None
exercise_descriptions: dict = {}
current_exercise: typing.Optional[str] = None

def _load_exercise_data() -> typing.Optional[pd.DataFrame]:
    paths = [
        'exercise/ThapparHackathon/Dataset/combined_dataset.csv',
        'exercise/ThapparHackathon/Dataset/exercise_angles.csv',
        'Dataset/combined_dataset.csv'
        #'Dataset/exercise_angles.csv'
    ]
    for p in paths:
        pth = pathlib.Path(p)
        if pth.exists():
            try:
                df = pd.read_csv(pth)
                if 'Label' in df.columns:
                    df['Label'] = df['Label'].astype(str).str.strip()
                return df
            except Exception as e:
                print("Error loading dataset", p, e)
    print("No exercise dataset found.")
    return None

def _load_exercise_descriptions() -> dict:
    p = pathlib.Path('exercise/ThapparHackathon/Dataset/exercise_descriptions.json')
    if not p.exists():
        p = pathlib.Path('Dataset/exercise_descriptions.json')
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception as e:
            print("Error loading descriptions:", e)
    return {}

# load at startup
exercise_data = _load_exercise_data()
exercise_descriptions = _load_exercise_descriptions()

@app.before_first_request
def create_tables():
    """Create database tables"""
    db.create_all()
    # debug info
    print("Exercise dataset loaded:", (len(exercise_data) if exercise_data is not None else 0))
    print("Exercise descriptions loaded:", len(exercise_descriptions))

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'password', 'role']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'User already exists'}), 400
        
        # Create new user
        user = User(
            name=data['name'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role=data['role'],
            points=0,
            streak=0
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'message': 'User created successfully',
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'points': user.points,
                'streak': user.streak
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not check_password_hash(user.password_hash, data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'points': user.points,
                'streak': user.streak
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Patient Routes
@app.route('/api/patient/dashboard/<int:patient_id>', methods=['GET'])
@token_required
def get_patient_dashboard(current_user, patient_id):
    """Get patient dashboard data"""
    try:
        if current_user.role != 'patient' and current_user.id != patient_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        patient = User.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get today's sessions
        today = datetime.utcnow().date()
        today_sessions = ExerciseSession.query.filter(
            ExerciseSession.patient_id == patient_id,
            ExerciseSession.start_time >= today
        ).all()
        
        # Get current therapy plans
        therapy_plans = TherapyPlan.query.filter_by(patient_id=patient_id).all()
        
        # Get recent reward history
        rewards = RewardHistory.query.filter_by(patient_id=patient_id).order_by(
            RewardHistory.timestamp.desc()
        ).limit(10).all()
        
        return jsonify({
            'patient': {
                'id': patient.id,
                'name': patient.name,
                'points': patient.points,
                'streak': patient.streak
            },
            'todaySessions': len(today_sessions),
            'therapyPlans': [{
                'id': plan.id,
                'title': plan.title,
                'description': plan.description,
                'target_exercises': json.loads(plan.target_exercises) if plan.target_exercises else []
            } for plan in therapy_plans],
            'recentRewards': [{
                'id': reward.id,
                'points': reward.delta_points,
                'reason': reward.reason,
                'timestamp': reward.timestamp.isoformat()
            } for reward in rewards]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Exercise Routes
@app.route('/get_exercises', methods=['GET'])
@token_required
def get_exercises(current_user):
    """Get available exercises"""
    try:
        exercises = pose_detector.get_available_exercises()
        # merge dataset/description exercises for frontend convenience
        ds = [] if exercise_data is None else sorted(exercise_data['Label'].unique().tolist())
        descs = sorted(list(exercise_descriptions.keys()))
        merged = sorted(list({*exercises, *ds, *descs}))
         return jsonify({
            'exercises': merged,
            'dataset_exercises': ds,
            'description_exercises': descs
         }), 200
         
     except Exception as e:
         return jsonify({'error': str(e)}), 500

@app.route('/start_camera/<int:patient_id>/<exercise_name>', methods=['GET', 'POST'])
@token_required
def start_camera(current_user, patient_id, exercise_name):
    """Start camera for exercise"""
    try:
        if current_user.role != 'patient' and current_user.id != patient_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        success = pose_detector.start_camera(exercise_name)
        
        if success:
            # Create new exercise session
            session = ExerciseSession(
                patient_id=patient_id,
                exercise_name=exercise_name,
                start_time=datetime.utcnow(),
                reps=0,
                accuracy_score=0.0
            )
            db.session.add(session)
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'Camera started',
                'session_id': session.id
            }), 200
        else:
            return jsonify({'error': 'Failed to start camera'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Set current exercise (frontend uses when selecting before starting)
@app.route('/set_exercise/<string:exercise_name>', methods=['POST', 'GET'])
@token_required
def set_exercise(current_user, exercise_name):
    global current_exercise
    current_exercise = exercise_name
    try:
        if hasattr(pose_detector, 'set_exercise'):
            pose_detector.set_exercise(exercise_name)
    except Exception:
        pass
    return jsonify({'status': 'success', 'exercise': exercise_name}), 200


@app.route('/get_exercise_stats/<string:exercise_name>', methods=['GET'])
@token_required
def get_exercise_stats(current_user, exercise_name):
    if exercise_data is None:
        return jsonify({'error': 'Dataset not loaded'}), 400
    df = exercise_data[exercise_data['Label'] == exercise_name]
    if df.empty:
        return jsonify({'error': 'No samples for exercise'}), 404
    resp = {
        'sample_count': int(len(df)),
        'avg_shoulder_angle': float(df['Shoulder_Angle'].mean()) if 'Shoulder_Angle' in df.columns else None,
        'avg_elbow_angle': float(df['Elbow_Angle'].mean()) if 'Elbow_Angle' in df.columns else None,
        'avg_hip_angle': float(df['Hip_Angle'].mean()) if 'Hip_Angle' in df.columns else None
    }
    return jsonify(resp), 200

@app.route('/get_exercise_description/<string:exercise_name>', methods=['GET'])
@token_required
def get_exercise_description(current_user, exercise_name):
    desc = exercise_descriptions.get(exercise_name, {})
    return jsonify({
        'description': desc.get('description', 'No description available'),
        'instructions': desc.get('instructions', ''),
        'target_muscles': desc.get('target_muscles', ''),
        'difficulty': desc.get('difficulty', 'Unknown'),
        'reps': desc.get('reps', '')
    }), 200

@app.route('/api/session/rep_complete', methods=['POST'])
@token_required
def rep_complete(current_user):
    try:
        if hasattr(pose_detector, 'increment_rep'):
            pose_detector.increment_rep()
            return jsonify({'status': 'success'}), 200
        # else fallback: increment latest session in DB for this user
        last_session = ExerciseSession.query.filter_by(patient_id=current_user.id).order_by(ExerciseSession.start_time.desc()).first()
        if last_session:
            last_session.reps = (last_session.reps or 0) + 1
            db.session.commit()
            return jsonify({'status': 'success', 'reps': last_session.reps}), 200
    except Exception as e:
        print("rep_complete error:", e)
    return jsonify({'status': 'error'}), 500

@app.route('/api/session/submit', methods=['POST'])
@token_required
def submit_session(current_user):
    """Submit exercise session data"""
    try:
        data = request.get_json()
        
        session_id = data.get('session_id')
        reps = data.get('reps', 0)
        accuracy_score = data.get('accuracy_score', 0.0)
        
        session = ExerciseSession.query.get(session_id)
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        if session.patient_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Update session
        session.end_time = datetime.utcnow()
        session.reps = reps
        session.accuracy_score = accuracy_score
        
        # Calculate points
        points_earned = int(50 * (accuracy_score / 100))
        
        # Update user points
        current_user.points += points_earned
        
        # Add reward history
        reward = RewardHistory(
            patient_id=current_user.id,
            delta_points=points_earned,
            reason=f"Completed {session.exercise_name}",
            timestamp=datetime.utcnow()
        )
        
        db.session.add(reward)
        db.session.commit()
        
        # Emit session completion event
        socketio.emit('session_completed', {
            'patient_id': current_user.id,
            'exercise': session.exercise_name,
            'points_earned': points_earned,
            'accuracy': accuracy_score
        })
        
        return jsonify({
            'message': 'Session submitted successfully',
            'points_earned': points_earned,
            'total_points': current_user.points
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/feedback', methods=['GET'])
@token_required
def get_session_feedback(current_user):
    """Get real-time session feedback"""
    try:
        feedback = pose_detector.get_current_feedback()
        return jsonify(feedback), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Doctor Routes
@app.route('/api/doctor/patients', methods=['GET'])
@token_required
def get_doctor_patients(current_user):
    """Get patients for doctor"""
    try:
        if current_user.role != 'doctor':
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get all patients with their therapy plans
        patients = User.query.filter_by(role='patient').all()
        
        patient_data = []
        for patient in patients:
            # Calculate progress percentage
            total_sessions = ExerciseSession.query.filter_by(patient_id=patient.id).count()
            completed_sessions = ExerciseSession.query.filter(
                ExerciseSession.patient_id == patient.id,
                ExerciseSession.end_time.isnot(None)
            ).count()
            
            progress_percent = (completed_sessions / max(total_sessions, 1)) * 100
            
            # Get last active date
            last_session = ExerciseSession.query.filter_by(
                patient_id=patient.id
            ).order_by(ExerciseSession.start_time.desc()).first()
            
            last_active = last_session.start_time if last_session else None
            
            patient_data.append({
                'id': patient.id,
                'name': patient.name,
                'email': patient.email,
                'progress_percent': round(progress_percent, 1),
                'last_active': last_active.isoformat() if last_active else None,
                'points': patient.points,
                'streak': patient.streak
            })
        
        return jsonify({'patients': patient_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/doctor/patient/<int:patient_id>', methods=['GET'])
@token_required
def get_patient_details(current_user, patient_id):
    """Get detailed patient information"""
    try:
        if current_user.role != 'doctor':
            return jsonify({'error': 'Unauthorized'}), 403
        
        patient = User.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get exercise sessions
        sessions = ExerciseSession.query.filter_by(patient_id=patient_id).order_by(
            ExerciseSession.start_time.desc()
        ).all()
        
        # Get therapy plans
        therapy_plans = TherapyPlan.query.filter_by(patient_id=patient_id).all()
        
        return jsonify({
            'patient': {
                'id': patient.id,
                'name': patient.name,
                'email': patient.email,
                'points': patient.points,
                'streak': patient.streak
            },
            'sessions': [{
                'id': session.id,
                'exercise_name': session.exercise_name,
                'start_time': session.start_time.isoformat(),
                'end_time': session.end_time.isoformat() if session.end_time else None,
                'reps': session.reps,
                'accuracy_score': session.accuracy_score
            } for session in sessions],
            'therapy_plans': [{
                'id': plan.id,
                'title': plan.title,
                'description': plan.description,
                'target_exercises': json.loads(plan.target_exercises) if plan.target_exercises else [],
                'doctor_id': plan.doctor_id
            } for plan in therapy_plans]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/therapy-plan', methods=['POST'])
@token_required
def create_therapy_plan(current_user):
    """Create therapy plan"""
    try:
        if current_user.role != 'doctor':
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        plan = TherapyPlan(
            doctor_id=current_user.id,
            patient_id=data['patient_id'],
            title=data['title'],
            description=data['description'],
            target_exercises=json.dumps(data['target_exercises'])
        )
        
        db.session.add(plan)
        db.session.commit()
        
        # Emit plan update event
        socketio.emit('plan_updated', {
            'patient_id': data['patient_id'],
            'plan_id': plan.id
        })
        
        return jsonify({
            'message': 'Therapy plan created successfully',
            'plan_id': plan.id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# WebSocket Events
@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('join_room')
def handle_join_room(data):
    room = data['room']
    join_room(room)
    emit('status', {'msg': f'Joined room {room}'})

@socketio.on('leave_room')
def handle_leave_room(data):
    room = data['room']
    leave_room(room)
    emit('status', {'msg': f'Left room {room}'})

@app.route('/api/video_feed')
def api_video_feed():
    return Response(generate_frames(pose_detector), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=8000, debug=True)
