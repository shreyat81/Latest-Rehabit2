from flask import Flask, render_template, request, jsonify, Response
import cv2
import numpy as np
import pandas as pd
import mediapipe as mp
import json
import os
from datetime import datetime
import threading
import time

app = Flask(__name__)

# Global variables for video processing
camera = None
is_camera_active = False
current_exercise = None
exercise_data = None

# Load the exercise dataset
def load_exercise_data():
    try:
        # Try to load combined dataset first, fallback to original
        try:
            df = pd.read_csv('Dataset/combined_exercises.csv')
            print(f"Loaded combined dataset with {len(df)} samples")
        except:
            df = pd.read_csv('Dataset/exercise_angles.csv')
            print(f"Loaded original dataset with {len(df)} samples")
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None

# Initialize MediaPipe
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

def calculate_angle(a, b, c):
    """Calculate angle between three points"""
    a = np.array([a.x, a.y])
    b = np.array([b.x, b.y])
    c = np.array([c.x, c.y])
    
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360 - angle
    
    return angle

def calculate_ground_angle(point, ground_y):
    """Calculate angle relative to ground"""
    if point.y < ground_y:
        return 90.0
    else:
        return 90.0

def get_body_angles(landmarks):
    """Extract all body angles from pose landmarks"""
    angles = {}
    
    # Shoulder angles
    if landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER] and landmarks[mp_pose.PoseLandmark.LEFT_ELBOW] and landmarks[mp_pose.PoseLandmark.LEFT_WRIST]:
        angles['left_shoulder'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.LEFT_ELBOW],
            landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
        )
    
    if landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER] and landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW] and landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]:
        angles['right_shoulder'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW],
            landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
        )
    
    # Elbow angles
    if landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER] and landmarks[mp_pose.PoseLandmark.LEFT_ELBOW] and landmarks[mp_pose.PoseLandmark.LEFT_WRIST]:
        angles['left_elbow'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.LEFT_ELBOW],
            landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
        )
    
    if landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER] and landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW] and landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]:
        angles['right_elbow'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW],
            landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
        )
    
    # Hip angles
    if landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER] and landmarks[mp_pose.PoseLandmark.LEFT_HIP] and landmarks[mp_pose.PoseLandmark.LEFT_KNEE]:
        angles['left_hip'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.LEFT_HIP],
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
        )
    
    if landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER] and landmarks[mp_pose.PoseLandmark.RIGHT_HIP] and landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]:
        angles['right_hip'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER],
            landmarks[mp_pose.PoseLandmark.RIGHT_HIP],
            landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]
        )
    
    # Knee angles
    if landmarks[mp_pose.PoseLandmark.LEFT_HIP] and landmarks[mp_pose.PoseLandmark.LEFT_KNEE] and landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]:
        angles['left_knee'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.LEFT_HIP],
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE],
            landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
        )
    
    if landmarks[mp_pose.PoseLandmark.RIGHT_HIP] and landmarks[mp_pose.PoseLandmark.RIGHT_KNEE] and landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]:
        angles['right_knee'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.RIGHT_HIP],
            landmarks[mp_pose.PoseLandmark.RIGHT_KNEE],
            landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
        )
    
    # Ankle angles
    if landmarks[mp_pose.PoseLandmark.LEFT_KNEE] and landmarks[mp_pose.PoseLandmark.LEFT_ANKLE] and landmarks[mp_pose.PoseLandmark.LEFT_FOOT_INDEX]:
        angles['left_ankle'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE],
            landmarks[mp_pose.PoseLandmark.LEFT_ANKLE],
            landmarks[mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
        )
    
    if landmarks[mp_pose.PoseLandmark.RIGHT_KNEE] and landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE] and landmarks[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]:
        angles['right_ankle'] = calculate_angle(
            landmarks[mp_pose.PoseLandmark.RIGHT_KNEE],
            landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE],
            landmarks[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]
        )
    
    return angles

def compare_angles(current_angles, target_exercise):
    """Compare current angles with target exercise angles"""
    if exercise_data is None or target_exercise not in exercise_data['Label'].values:
        return "Unknown exercise", 0.0
    
    # Get target angles for the exercise
    exercise_samples = exercise_data[exercise_data['Label'] == target_exercise]
    
    if len(exercise_samples) == 0:
        return "No data for exercise", 0.0
    
    # Calculate similarity score
    total_score = 0
    comparisons = 0
    
    for _, sample in exercise_samples.iterrows():
        score = 0
        count = 0
        
        # Compare shoulder angles
        if 'left_shoulder' in current_angles and not pd.isna(sample['Shoulder_Angle']):
            diff = abs(current_angles['left_shoulder'] - sample['Shoulder_Angle'])
            score += max(0, 100 - diff)
            count += 1
        
        # Compare elbow angles
        if 'left_elbow' in current_angles and not pd.isna(sample['Elbow_Angle']):
            diff = abs(current_angles['left_elbow'] - sample['Elbow_Angle'])
            score += max(0, 100 - diff)
            count += 1
        
        # Compare hip angles
        if 'left_hip' in current_angles and not pd.isna(sample['Hip_Angle']):
            diff = abs(current_angles['left_hip'] - sample['Hip_Angle'])
            score += max(0, 100 - diff)
            count += 1
        
        # Compare knee angles
        if 'left_knee' in current_angles and not pd.isna(sample['Knee_Angle']):
            diff = abs(current_angles['left_knee'] - sample['Knee_Angle'])
            score += max(0, 100 - diff)
            count += 1
        
        # Compare ankle angles
        if 'left_ankle' in current_angles and not pd.isna(sample['Ankle_Angle']):
            diff = abs(current_angles['left_ankle'] - sample['Ankle_Angle'])
            score += max(0, 100 - diff)
            count += 1
        
        if count > 0:
            total_score += score / count
            comparisons += 1
    
    if comparisons > 0:
        average_score = total_score / comparisons
        if average_score >= 80:
            return "Correct form!", average_score
        elif average_score >= 60:
            return "Good form, minor adjustments needed", average_score
        elif average_score >= 40:
            return "Form needs improvement", average_score
        else:
            return "Incorrect form, please check posture", average_score
    else:
        return "Unable to analyze form", 0.0

def generate_frames():
    """Generate video frames with pose detection"""
    global camera, is_camera_active, current_exercise
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5) as pose:
        
        while is_camera_active:
            if camera is None:
                break
                
            success, frame = camera.read()
            if not success:
                break
            
            # Flip the frame horizontally for a later selfie-view display
            frame = cv2.flip(frame, 1)
            
            # Convert the BGR image to RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            
            # Draw the pose annotation on the image
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Extract angles and analyze form
            current_angles = {}
            form_feedback = "No pose detected"
            form_score = 0.0
            
            if results.pose_landmarks:
                current_angles = get_body_angles(results.pose_landmarks.landmark)
                
                if current_exercise and current_angles:
                    form_feedback, form_score = compare_angles(current_angles, current_exercise)
                
                # Draw pose landmarks
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())
            
            # Add text overlay
            cv2.putText(image, f"Exercise: {current_exercise or 'None'}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(image, f"Feedback: {form_feedback}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(image, f"Score: {form_score:.1f}%", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Display current angles
            y_offset = 120
            for angle_name, angle_value in current_angles.items():
                cv2.putText(image, f"{angle_name}: {angle_value:.1f}°", (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                y_offset += 20
            
            # Encode the frame
            ret, buffer = cv2.imencode('.jpg', image)
            if not ret:
                continue
            
            frame_data = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/start_camera')
def start_camera():
    """Start the camera"""
    global camera, is_camera_active
    
    if not is_camera_active:
        camera = cv2.VideoCapture(1)
        if camera.isOpened():
            is_camera_active = True
            return jsonify({'status': 'success', 'message': 'Camera started'})
        else:
            return jsonify({'status': 'error', 'message': 'Failed to start camera'})
    else:
        return jsonify({'status': 'error', 'message': 'Camera already active'})

@app.route('/stop_camera')
def stop_camera():
    """Stop the camera"""
    global camera, is_camera_active
    
    if is_camera_active:
        is_camera_active = False
        if camera:
            camera.release()
            camera = None
        return jsonify({'status': 'success', 'message': 'Camera stopped'})
    else:
        return jsonify({'status': 'error', 'message': 'Camera not active'})

@app.route('/set_exercise/<exercise_name>')
def set_exercise(exercise_name):
    """Set the current exercise to analyze"""
    global current_exercise
    
    # Get available exercises from dataset
    if exercise_data is not None:
        available_exercises = exercise_data['Label'].unique().tolist()
        if exercise_name in available_exercises:
            current_exercise = exercise_name
            return jsonify({
                'status': 'success', 
                'message': f'Exercise set to {exercise_name}',
                'available_exercises': available_exercises
            })
        else:
            return jsonify({
                'status': 'error', 
                'message': f'Exercise {exercise_name} not found',
                'available_exercises': available_exercises
            })
    else:
        return jsonify({'status': 'error', 'message': 'Dataset not loaded'})

@app.route('/get_exercises')
def get_exercises():
    """Get list of available exercises"""
    if exercise_data is not None:
        exercises = exercise_data['Label'].unique().tolist()
        return jsonify({'exercises': exercises})
    else:
        return jsonify({'exercises': []})

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/get_exercise_stats/<exercise_name>')
def get_exercise_stats(exercise_name):
    """Get statistics for a specific exercise"""
    if exercise_data is not None:
        exercise_samples = exercise_data[exercise_data['Label'] == exercise_name]
        if len(exercise_samples) > 0:
            stats = {
                'exercise': exercise_name,
                'sample_count': len(exercise_samples),
                'avg_shoulder_angle': exercise_samples['Shoulder_Angle'].mean(),
                'avg_elbow_angle': exercise_samples['Elbow_Angle'].mean(),
                'avg_hip_angle': exercise_samples['Hip_Angle'].mean(),
                'avg_knee_angle': exercise_samples['Knee_Angle'].mean(),
                'avg_ankle_angle': exercise_samples['Ankle_Angle'].mean()
            }
            return jsonify(stats)
    
    return jsonify({'error': 'Exercise not found'})

@app.route('/get_exercise_description/<exercise_name>')
def get_exercise_description(exercise_name):
    """Get description and instructions for a specific exercise"""
    try:
        import json
        with open('Dataset/exercise_descriptions.json', 'r') as f:
            descriptions = json.load(f)
        
        if exercise_name in descriptions:
            return jsonify(descriptions[exercise_name])
        else:
            return jsonify({
                'description': f'Exercise: {exercise_name}',
                'instructions': 'Perform the exercise with proper form',
                'target_muscles': 'Various muscles',
                'difficulty': 'Beginner',
                'reps': '10-15 per set'
            })
    except Exception as e:
        return jsonify({
            'description': f'Exercise: {exercise_name}',
            'instructions': 'Perform the exercise with proper form',
            'target_muscles': 'Various muscles',
            'difficulty': 'Beginner',
            'reps': '10-15 per set'
        })

@app.route('/get_form_feedback')
def get_form_feedback():
    """Get real-time form feedback for testing"""
    import random
    import time
    
    # Simulate form feedback for demonstration
    scores = [85, 45, 75, 30, 90, 60, 25, 80]
    statuses = [
        'Correct form!',
        'Incorrect form, please check posture',
        'Good form, minor adjustments needed',
        'Form needs improvement',
        'Correct form!',
        'Form needs improvement',
        'Incorrect form, please check posture',
        'Correct form!'
    ]
    
    score = random.choice(scores)
    status = random.choice(statuses)
    
    return jsonify({
        'score': score,
        'status': status,
        'timestamp': time.time()
    })

if __name__ == '__main__':
    # Load exercise data on startup
    exercise_data = load_exercise_data()
    if exercise_data is not None:
        print(f"Loaded {len(exercise_data)} exercise samples")
        print(f"Available exercises: {exercise_data['Label'].unique()}")
    else:
        print("Warning: Could not load exercise dataset")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 