from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
import threading
import time
from datetime import datetime

from models import db, init_db
from auth import auth_bp
from routes import api_bp
from pose_detection import PoseDetector
from websocket_handler import WebSocketHandler

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///rehabit.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
CORS(app, origins=["http://localhost:3000", "http://localhost:5000"])
socketio = SocketIO(app, cors_allowed_origins=["http://localhost:3000", "http://localhost:5000"], path='/ws')
init_db(app)

# Initialize pose detector
pose_detector = PoseDetector()

# Initialize WebSocket handler
websocket_handler = WebSocketHandler(socketio)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(api_bp, url_prefix='/api')

# Global variables for camera state
camera_state = {
    'active': False,
    'patient_id': None,
    'exercise_name': None,
    'session_data': []
}

@app.route('/api/get_exercises')
def get_exercises():
    """Get available exercises"""
    exercises = pose_detector.get_available_exercises()
    return jsonify({'exercises': exercises})

@app.route('/api/start_camera/<int:patient_id>/<exercise_name>')
def start_camera(patient_id, exercise_name):
    """Start camera for exercise session"""
    global camera_state
    
    try:
        if pose_detector.start_camera():
            camera_state['active'] = True
            camera_state['patient_id'] = patient_id
            camera_state['exercise_name'] = exercise_name
            camera_state['session_data'] = []
            
            # Emit to WebSocket clients
            websocket_handler.emit_session_started(patient_id, exercise_name)
            
            return jsonify({
                'status': 'success',
                'message': 'Camera started successfully'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to start camera'
            }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/stop_camera')
def stop_camera():
    """Stop camera and end session"""
    global camera_state
    
    try:
        pose_detector.stop_camera()
        
        # Save session data if available
        if camera_state['active'] and camera_state['session_data']:
            from models import ExerciseSession
            
            session = ExerciseSession(
                patient_id=camera_state['patient_id'],
                exercise_name=camera_state['exercise_name'],
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow(),
                reps=len(camera_state['session_data']),
                accuracy_score=sum(d['accuracy'] for d in camera_state['session_data']) / len(camera_state['session_data'])
            )
            
            db.session.add(session)
            db.session.commit()
            
            # Emit session completed
            websocket_handler.emit_session_completed(camera_state['patient_id'], session.id)
        
        camera_state = {
            'active': False,
            'patient_id': None,
            'exercise_name': None,
            'session_data': []
        }
        
        return jsonify({
            'status': 'success',
            'message': 'Camera stopped and session saved'
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/pause_camera', methods=['POST'])
def pause_camera():
    """Pause/resume camera"""
    global camera_state
    
    try:
        pose_detector.toggle_pause()
        return jsonify({
            'status': 'success',
            'message': 'Camera toggled'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/video_feed')
def video_feed():
    """Stream video feed with pose detection"""
    def generate():
        for frame_data in pose_detector.generate_frames(camera_state['exercise_name']):
            # Store accuracy data for session
            if camera_state['active'] and 'accuracy' in frame_data:
                camera_state['session_data'].append({
                    'timestamp': datetime.utcnow(),
                    'accuracy': frame_data['accuracy']
                })
                
                # Emit real-time feedback
                websocket_handler.emit_exercise_feedback(
                    camera_state['patient_id'],
                    frame_data['accuracy'],
                    frame_data.get('feedback', '')
                )
            
            yield frame_data['frame']
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/session/feedback')
def session_feedback():
    """Get real-time session feedback"""
    if camera_state['active'] and camera_state['session_data']:
        latest = camera_state['session_data'][-1]
        return jsonify({
            'accuracy': latest['accuracy'],
            'timestamp': latest['timestamp'].isoformat()
        })
    
    return jsonify({'accuracy': 0, 'timestamp': None})

# WebSocket events
@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('join_room')
def handle_join_room(data):
    """Join a room for patient/doctor updates"""
    room = data.get('room')
    if room:
        from flask_socketio import join_room
        join_room(room)
        emit('joined_room', {'room': room})

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Run seed data
        from seed_data import seed_database
        seed_database()
    
    # Run the app
    socketio.run(app, host='0.0.0.0', port=8000, debug=True)
