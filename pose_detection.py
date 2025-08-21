# import threading
# import time
# import cv2
# import numpy as np
# import mediapipe as mp
# from datetime import datetime
# from dataset_loader import load_exercise_data

# class PoseDetector:
#     """Real-time pose detection and exercise analysis"""
    
#     def __init__(self):
#         # Initialize MediaPipe
#         self.mp_pose = mp.solutions.pose
#         self.mp_drawing = mp.solutions.drawing_utils
#         self.mp_drawing_styles = mp.solutions.drawing_styles
        
#         # Global variables for video processing
#         self.camera = None
#         self.capture_thread = None
#         self.stop_event = threading.Event()
#         self.frame_lock = threading.Lock()
#         self.latest_frame = None               # raw BGR frame
#         self.is_active = False
#         self.exercise = None
#         self.reps = 0
#         self.live_feedback = {
#             "reps": 0,
#             "sets": 1,
#             "score": 0.0,
#             "feedback": [],
#             "is_paused": False
#         }
        
#         # Load exercise dataset
#         self.load_exercise_data()
    
#     def load_exercise_data(self):
#         """Load exercise dataset"""
#         try:
#             self.exercise_data = load_exercise_data()
#             if self.exercise_data is not None:
#                 print(f"Loaded exercise dataset with {len(self.exercise_data)} samples")
#             else:
#                 print("Warning: No exercise dataset loaded")
#         except Exception as e:
#             print(f"Error loading exercise dataset: {e}")
#             self.exercise_data = None
    
#     def calculate_angle(self, a, b, c):
#         """Calculate angle between three points"""
#         a = np.array([a.x, a.y])
#         b = np.array([b.x, b.y])
#         c = np.array([c.x, c.y])
        
#         radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
#         angle = np.abs(radians * 180.0 / np.pi)
        
#         if angle > 180.0:
#             angle = 360 - angle
        
#         return angle
    
#     def get_body_angles(self, landmarks):
#         """Extract all body angles from pose landmarks"""
#         angles = {}
        
#         try:
#             # Left arm angles
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.LEFT_SHOULDER, 
#                                             self.mp_pose.PoseLandmark.LEFT_ELBOW, 
#                                             self.mp_pose.PoseLandmark.LEFT_WRIST]):
#                 angles['left_shoulder'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
#                 )
#                 angles['left_elbow'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
#                 )
            
#             # Right arm angles
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER, 
#                                             self.mp_pose.PoseLandmark.RIGHT_ELBOW, 
#                                             self.mp_pose.PoseLandmark.RIGHT_WRIST]):
#                 angles['right_shoulder'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
#                 )
#                 angles['right_elbow'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
#                 )
            
#             # Hip angles
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.LEFT_SHOULDER, 
#                                             self.mp_pose.PoseLandmark.LEFT_HIP, 
#                                             self.mp_pose.PoseLandmark.LEFT_KNEE]):
#                 angles['left_hip'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE]
#                 )
            
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER, 
#                                             self.mp_pose.PoseLandmark.RIGHT_HIP, 
#                                             self.mp_pose.PoseLandmark.RIGHT_KNEE]):
#                 angles['right_hip'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE]
#                 )
            
#             # Knee angles
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.LEFT_HIP, 
#                                             self.mp_pose.PoseLandmark.LEFT_KNEE, 
#                                             self.mp_pose.PoseLandmark.LEFT_ANKLE]):
#                 angles['left_knee'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
#                 )
            
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.RIGHT_HIP, 
#                                             self.mp_pose.PoseLandmark.RIGHT_KNEE, 
#                                             self.mp_pose.PoseLandmark.RIGHT_ANKLE]):
#                 angles['right_knee'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
#                 )
            
#             # Ankle angles
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.LEFT_KNEE, 
#                                             self.mp_pose.PoseLandmark.LEFT_ANKLE, 
#                                             self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]):
#                 angles['left_ankle'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
#                 )
            
#             if all(landmarks[idx] for idx in [self.mp_pose.PoseLandmark.RIGHT_KNEE, 
#                                             self.mp_pose.PoseLandmark.RIGHT_ANKLE, 
#                                             self.mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]):
#                 angles['right_ankle'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]
#                 )
                
#         except Exception as e:
#             print(f"Error calculating angles: {e}")
        
#         return angles
    
#     def compare_angles(self, current_angles, target_exercise):
#         """Compare current angles with target exercise angles"""
#         if self.exercise_data is None or target_exercise not in self.exercise_data['Label'].values:
#             return "Unknown exercise", 0.0
        
#         # Get target angles for the exercise
#         exercise_samples = self.exercise_data[self.exercise_data['Label'] == target_exercise]
        
#         if len(exercise_samples) == 0:
#             return "No data for exercise", 0.0
        
#         # Calculate similarity score
#         total_score = 0
#         comparisons = 0
        
#         for _, sample in exercise_samples.iterrows():
#             score = 0
#             count = 0
            
#             # Compare shoulder angles
#             if 'left_shoulder' in current_angles and not pd.isna(sample.get('Shoulder_Angle')):
#                 diff = abs(current_angles['left_shoulder'] - sample['Shoulder_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare elbow angles
#             if 'left_elbow' in current_angles and not pd.isna(sample.get('Elbow_Angle')):
#                 diff = abs(current_angles['left_elbow'] - sample['Elbow_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare hip angles
#             if 'left_hip' in current_angles and not pd.isna(sample.get('Hip_Angle')):
#                 diff = abs(current_angles['left_hip'] - sample['Hip_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare knee angles
#             if 'left_knee' in current_angles and not pd.isna(sample.get('Knee_Angle')):
#                 diff = abs(current_angles['left_knee'] - sample['Knee_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare ankle angles
#             if 'left_ankle' in current_angles and not pd.isna(sample.get('Ankle_Angle')):
#                 diff = abs(current_angles['left_ankle'] - sample['Ankle_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             if count > 0:
#                 total_score += score / count
#                 comparisons += 1
        
#         if comparisons > 0:
#             average_score = total_score / comparisons
#             if average_score >= 80:
#                 return "Excellent form!", average_score
#             elif average_score >= 60:
#                 return "Good form, minor adjustments needed", average_score
#             elif average_score >= 40:
#                 return "Form needs improvement", average_score
#             else:
#                 return "Incorrect form, please check posture", average_score
#         else:
#             return "Unable to analyze form", 0.0
    
#     def _open_camera(self, start_index=0, max_index=3):
#         # try a few indices to be robust on different machines
#         for idx in range(start_index, max_index + 1):
#             cap = cv2.VideoCapture(idx, cv2.CAP_ANY)
#             if not cap or not cap.isOpened():
#                 try:
#                     cap.release()
#                 except Exception:
#                     pass
#                 continue
#             # quick read test
#             ret, frame = cap.read()
#             if ret and frame is not None:
#                 return cap
#             try:
#                 cap.release()
#             except Exception:
#                 pass
#         return None

#     def start_camera(self, exercise_name=None):
#         if self.is_active:
#             return True
#         self.exercise = exercise_name
#         self.stop_event.clear()
#         self.camera = self._open_camera()
#         if not self.camera:
#             return False
#         # optional: set resolution
#         try:
#             self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
#             self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
#             self.camera.set(cv2.CAP_PROP_FPS, 30)
#         except Exception:
#             pass

#         # initial read to ensure frames
#         ret, frame = self.camera.read()
#         if not ret or frame is None:
#             try:
#                 self.camera.release()
#             except Exception:
#                 pass
#             self.camera = None
#             return False

#         with self.frame_lock:
#             self.latest_frame = frame.copy()

#         self.is_active = True
#         self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
#         self.capture_thread.start()
#         return True

#     def _capture_loop(self):
#         reconnect_attempts = 0
#         while not self.stop_event.is_set():
#             if not self.camera or not getattr(self.camera, "isOpened", lambda: False)():
#                 # attempt reconnect a few times
#                 if reconnect_attempts < 5:
#                     reconnect_attempts += 1
#                     try:
#                         self.camera = self._open_camera()
#                     except Exception:
#                         self.camera = None
#                     time.sleep(0.5)
#                     continue
#                 else:
#                     break
#             ret, frame = self.camera.read()
#             if not ret or frame is None:
#                 # short backoff and try again
#                 time.sleep(0.05)
#                 continue
#             with self.frame_lock:
#                 self.latest_frame = frame.copy()
#             # small sleep to yield CPU
#             time.sleep(0.01)
#         # cleanup on exit
#         try:
#             if self.camera:
#                 self.camera.release()
#         except Exception:
#             pass
#         self.camera = None
#         self.is_active = False

#     def stop_camera(self):
#         self.stop_event.set()
#         if self.capture_thread and self.capture_thread.is_alive():
#             self.capture_thread.join(timeout=1.0)
#         try:
#             if self.camera:
#                 self.camera.release()
#         except Exception:
#             pass
#         self.camera = None
#         self.latest_frame = None
#         self.is_active = False
#         # reset feedback
#         self.live_feedback = {"reps": 0, "sets": 1, "score": 0.0, "feedback": [], "is_paused": False}

#     def increment_rep(self):
#         self.reps += 1
#         self.live_feedback['reps'] = self.reps

#     def get_current_feedback(self):
#         return self.live_feedback

#     def get_available_exercises(self):
#         # return list of supported exercises by detector
#         # keep simple for now
#         return ["Arm Curl", "Ankle Pump", "Squat", "Knee Extension"]

# # generator that uses detector.latest_frame and runs Mediapipe processing
# def generate_frames(detector: PoseDetector):
#     mp_pose = mp.solutions.pose
#     mp_drawing = mp.solutions.drawing_utils
#     mp_styles = mp.solutions.drawing_styles

#     # if detector not active, return tiny blank image once so client doesn't hang
#     if not detector.is_active:
#         blank = np.zeros((2, 2, 3), dtype=np.uint8)
#         ret, buf = cv2.imencode('.jpg', blank)
#         if ret:
#             yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buf.tobytes() + b'\r\n')
#         return

#     with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
#         while detector.is_active:
#             if detector.live_feedback.get('is_paused', False):
#                 time.sleep(0.05)
#                 continue

#             frame = None
#             with detector.frame_lock:
#                 if detector.latest_frame is not None:
#                     frame = detector.latest_frame.copy()

#             if frame is None:
#                 # no frame yet — small wait
#                 time.sleep(0.02)
#                 continue

#             # mirror for natural webcam UX
#             frame = cv2.flip(frame, 1)
#             image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             image.flags.writeable = False
#             results = pose.process(image)
#             image.flags.writeable = True
#             image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

#             # compute simple feedback and draw landmarks
#             if results.pose_landmarks:
#                 try:
#                     mp_drawing.draw_landmarks(
#                         image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
#                         landmark_drawing_spec=mp_styles.get_default_pose_landmarks_style()
#                     )
#                 except Exception:
#                     pass

#                 # update detector.live_feedback.score small placeholder (consumer can replace)
#                 detector.live_feedback['score'] = float(round( (detector.live_feedback.get('score',0) + 0.1) % 100, 1))

#             # encode and yield
#             ret, buffer = cv2.imencode('.jpg', image)
#             if not ret:
#                 time.sleep(0.01)
#                 continue
#             frame_bytes = buffer.tobytes()
#             yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
#     # when loop exits, ensure detector stopped
#     detector.stop_camera()
