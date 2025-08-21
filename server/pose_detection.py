import cv2
import numpy as np
import pandas as pd
import mediapipe as mp
import json
import os
from datetime import datetime
import threading
import time

class PoseDetector:
    def __init__(self):
        # Initialize MediaPipe
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Camera state
        self.camera = None
        self.is_active = False
        self.is_paused = False
        self.current_exercise = None
        
        # Load exercise data
        self.exercise_data = self.load_exercise_data()
        
        # Initialize pose detection
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def load_exercise_data(self):
        """Load exercise dataset"""
        try:
            # Try to load combined dataset first, fallback to original
            try:
                df = pd.read_csv('Dataset/exercise_angles.csv')
                print(f"Loaded dataset with {len(df)} samples")
            except:
                df = pd.read_csv('Dataset/exercise_angles.csv')
                print(f"Loaded original dataset with {len(df)} samples")
            return df
        except Exception as e:
            print(f"Error loading dataset: {e}")
            # Return empty DataFrame with expected columns
            return pd.DataFrame(columns=['Label', 'Shoulder_Angle', 'Elbow_Angle', 'Hip_Angle', 'Knee_Angle', 'Ankle_Angle'])
    
    def get_available_exercises(self):
        """Get list of available exercises"""
        if self.exercise_data is not None and not self.exercise_data.empty:
            return self.exercise_data['Label'].unique().tolist()
        return [
            'Arm Raises',
            'Squats', 
            'Lunges',
            'Shoulder Rolls',
            'Leg Extensions',
            'Bicep Curls'
        ]
    
    def calculate_angle(self, a, b, c):
        """Calculate angle between three points"""
        a = np.array([a.x, a.y])
        b = np.array([b.x, b.y])
        c = np.array([c.x, c.y])
        
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
        
        return angle
    
    def get_body_angles(self, landmarks):
        """Extract all body angles from pose landmarks"""
        angles = {}
        
        try:
            # Left shoulder angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_ELBOW, 
                                        self.mp_pose.PoseLandmark.LEFT_SHOULDER,
                                        self.mp_pose.PoseLandmark.LEFT_HIP]):
                angles['left_shoulder'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
                )
            
            # Right shoulder angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_ELBOW,
                                        self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
                                        self.mp_pose.PoseLandmark.RIGHT_HIP]):
                angles['right_shoulder'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
                )
            
            # Left elbow angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_SHOULDER,
                                        self.mp_pose.PoseLandmark.LEFT_ELBOW,
                                        self.mp_pose.PoseLandmark.LEFT_WRIST]):
                angles['left_elbow'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
                )
            
            # Right elbow angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
                                        self.mp_pose.PoseLandmark.RIGHT_ELBOW,
                                        self.mp_pose.PoseLandmark.RIGHT_WRIST]):
                angles['right_elbow'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
                )
            
            # Left hip angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_SHOULDER,
                                        self.mp_pose.PoseLandmark.LEFT_HIP,
                                        self.mp_pose.PoseLandmark.LEFT_KNEE]):
                angles['left_hip'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE]
                )
            
            # Right hip angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
                                        self.mp_pose.PoseLandmark.RIGHT_HIP,
                                        self.mp_pose.PoseLandmark.RIGHT_KNEE]):
                angles['right_hip'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE]
                )
            
            # Left knee angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_HIP,
                                        self.mp_pose.PoseLandmark.LEFT_KNEE,
                                        self.mp_pose.PoseLandmark.LEFT_ANKLE]):
                angles['left_knee'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
                )
            
            # Right knee angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_HIP,
                                        self.mp_pose.PoseLandmark.RIGHT_KNEE,
                                        self.mp_pose.PoseLandmark.RIGHT_ANKLE]):
                angles['right_knee'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
                )
            
            # Left ankle angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_KNEE,
                                        self.mp_pose.PoseLandmark.LEFT_ANKLE,
                                        self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]):
                angles['left_ankle'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE],
                    landmarks[self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
                )
            
            # Right ankle angle
            if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_KNEE,
                                        self.mp_pose.PoseLandmark.RIGHT_ANKLE,
                                        self.mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]):
                angles['right_ankle'] = self.calculate_angle(
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE],
                    landmarks[self.mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]
                )
                
        except Exception as e:
            print(f"Error calculating angles: {e}")
        
        return angles
    
    def compare_angles(self, current_angles, target_exercise):
        """Compare current angles with target exercise angles"""
        if self.exercise_data is None or self.exercise_data.empty:
            return "Exercise data not available", 0.0
        
        if target_exercise not in self.exercise_data['Label'].values:
            return "Unknown exercise", 0.0
        
        # Get target angles for the exercise
        exercise_samples = self.exercise_data[self.exercise_data['Label'] == target_exercise]
        
        if len(exercise_samples) == 0:
            return "No data for exercise", 0.0
        
        # Calculate similarity score
        total_score = 0
        comparisons = 0
        
        for _, sample in exercise_samples.iterrows():
            score = 0
            count = 0
            
            # Compare shoulder angles
            if 'left_shoulder' in current_angles and not pd.isna(sample.get('Shoulder_Angle', np.nan)):
                diff = abs(current_angles['left_shoulder'] - sample['Shoulder_Angle'])
                score += max(0, 100 - diff)
                count += 1
            
            # Compare elbow angles
            if 'left_elbow' in current_angles and not pd.isna(sample.get('Elbow_Angle', np.nan)):
                diff = abs(current_angles['left_elbow'] - sample['Elbow_Angle'])
                score += max(0, 100 - diff)
                count += 1
            
            # Compare hip angles
            if 'left_hip' in current_angles and not pd.isna(sample.get('Hip_Angle', np.nan)):
                diff = abs(current_angles['left_hip'] - sample['Hip_Angle'])
                score += max(0, 100 - diff)
                count += 1
            
            # Compare knee angles
            if 'left_knee' in current_angles and not pd.isna(sample.get('Knee_Angle', np.nan)):
                diff = abs(current_angles['left_knee'] - sample['Knee_Angle'])
                score += max(0, 100 - diff)
                count += 1
            
            # Compare ankle angles
            if 'left_ankle' in current_angles and not pd.isna(sample.get('Ankle_Angle', np.nan)):
                diff = abs(current_angles['left_ankle'] - sample['Ankle_Angle'])
                score += max(0, 100 - diff)
                count += 1
            
            if count > 0:
                total_score += score / count
                comparisons += 1
        
        if comparisons > 0:
            average_score = total_score / comparisons
            if average_score >= 80:
                return "Excellent form!", average_score
            elif average_score >= 60:
                return "Good form, minor adjustments needed", average_score
            elif average_score >= 40:
                return "Form needs improvement", average_score
            else:
                return "Incorrect form, please check posture", average_score
        else:
            return "Unable to analyze form", 0.0
    
    def start_camera(self):
        """Start camera capture"""
        try:
            if not self.is_active:
                # Try different camera indices
                for i in range(3):
                    self.camera = cv2.VideoCapture(i)
                    if self.camera.isOpened():
                        self.is_active = True
                        return True
                    self.camera.release()
                
                return False
            return True
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def stop_camera(self):
        """Stop camera capture"""
        try:
            self.is_active = False
            if self.camera:
                self.camera.release()
                self.camera = None
        except Exception as e:
            print(f"Error stopping camera: {e}")
    
    def toggle_pause(self):
        """Toggle pause state"""
        self.is_paused = not self.is_paused
    
    def generate_frames(self, exercise_name=None):
        """Generate video frames with pose detection"""
        self.current_exercise = exercise_name
        
        while self.is_active:
            if self.camera is None:
                break
            
            if self.is_paused:
                time.sleep(0.1)
                continue
            
            success, frame = self.camera.read()
            if not success:
                break
            
            # Flip the frame horizontally for selfie-view
            frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = self.pose.process(image)
            
            # Draw pose annotations
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Extract angles and analyze form
            current_angles = {}
            form_feedback = "No pose detected"
            form_score = 0.0
            
            if results.pose_landmarks:
                current_angles = self.get_body_angles(results.pose_landmarks.landmark)
                
                if self.current_exercise and current_angles:
                    form_feedback, form_score = self.compare_angles(current_angles, self.current_exercise)
                
                # Draw pose landmarks
                self.mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
                )
            
            # Add text overlay
            cv2.putText(image, f"Exercise: {self.current_exercise or 'None'}", (10, 30), 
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
            
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', image)
            if not ret:
                continue
            
            frame_data = buffer.tobytes()
            
            yield {
                'frame': (b'--frame\r\n'
                         b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n'),
                'accuracy': form_score,
                'feedback': form_feedback,
                'angles': current_angles
            }
