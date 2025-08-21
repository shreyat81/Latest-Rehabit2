# import cv2
# import numpy as np
# import pandas as pd
# import mediapipe as mp
# import json
# import os
# from datetime import datetime
# import threading
# import time

# class PoseDetector:
#     def __init__(self):
#         # Initialize MediaPipe
#         self.mp_pose = mp.solutions.pose
#         self.mp_drawing = mp.solutions.drawing_utils
#         self.mp_drawing_styles = mp.solutions.drawing_styles
        
#         # Camera state
#         self.camera = None
#         self.is_active = False
#         self.is_paused = False
#         self.current_exercise = None
        
#         # Load exercise data
#         self.exercise_data = self.load_exercise_data()
        
#         # Initialize pose detection
#         self.pose = self.mp_pose.Pose(
#             min_detection_confidence=0.5,
#             min_tracking_confidence=0.5
#         )
    
#     def load_exercise_data(self):
#         """Load exercise dataset"""
#         try:
#             # Try to load combined dataset first, fallback to original
#             try:
#                 df = pd.read_csv('Dataset/exercise_angles.csv')
#                 print(f"Loaded dataset with {len(df)} samples")
#             except:
#                 df = pd.read_csv('Dataset/exercise_angles.csv')
#                 print(f"Loaded original dataset with {len(df)} samples")
#             return df
#         except Exception as e:
#             print(f"Error loading dataset: {e}")
#             # Return empty DataFrame with expected columns
#             return pd.DataFrame(columns=['Label', 'Shoulder_Angle', 'Elbow_Angle', 'Hip_Angle', 'Knee_Angle', 'Ankle_Angle'])
    
#     def get_available_exercises(self):
#         """Get list of available exercises"""
#         if self.exercise_data is not None and not self.exercise_data.empty:
#             return self.exercise_data['Label'].unique().tolist()
#         return [
#             'Arm Raises',
#             'Squats', 
#             'Lunges',
#             'Shoulder Rolls',
#             'Leg Extensions',
#             'Bicep Curls'
#         ]
    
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
#             # Left shoulder angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_ELBOW, 
#                                         self.mp_pose.PoseLandmark.LEFT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.LEFT_HIP]):
#                 angles['left_shoulder'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
#                 )
            
#             # Right shoulder angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_ELBOW,
#                                         self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.RIGHT_HIP]):
#                 angles['right_shoulder'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
#                 )
            
#             # Left elbow angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.LEFT_ELBOW,
#                                         self.mp_pose.PoseLandmark.LEFT_WRIST]):
#                 angles['left_elbow'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
#                 )
            
#             # Right elbow angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.RIGHT_ELBOW,
#                                         self.mp_pose.PoseLandmark.RIGHT_WRIST]):
#                 angles['right_elbow'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
#                 )
            
#             # Left hip angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.LEFT_HIP,
#                                         self.mp_pose.PoseLandmark.LEFT_KNEE]):
#                 angles['left_hip'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE]
#                 )
            
#             # Right hip angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
#                                         self.mp_pose.PoseLandmark.RIGHT_HIP,
#                                         self.mp_pose.PoseLandmark.RIGHT_KNEE]):
#                 angles['right_hip'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE]
#                 )
            
#             # Left knee angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_HIP,
#                                         self.mp_pose.PoseLandmark.LEFT_KNEE,
#                                         self.mp_pose.PoseLandmark.LEFT_ANKLE]):
#                 angles['left_knee'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
#                 )
            
#             # Right knee angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_HIP,
#                                         self.mp_pose.PoseLandmark.RIGHT_KNEE,
#                                         self.mp_pose.PoseLandmark.RIGHT_ANKLE]):
#                 angles['right_knee'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
#                 )
            
#             # Left ankle angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.LEFT_KNEE,
#                                         self.mp_pose.PoseLandmark.LEFT_ANKLE,
#                                         self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]):
#                 angles['left_ankle'] = self.calculate_angle(
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE],
#                     landmarks[self.mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
#                 )
            
#             # Right ankle angle
#             if all(landmarks[i] for i in [self.mp_pose.PoseLandmark.RIGHT_KNEE,
#                                         self.mp_pose.PoseLandmark.RIGHT_ANKLE,
#                                         self.mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]):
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
#         if self.exercise_data is None or self.exercise_data.empty:
#             return "Exercise data not available", 0.0
        
#         if target_exercise not in self.exercise_data['Label'].values:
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
#             if 'left_shoulder' in current_angles and not pd.isna(sample.get('Shoulder_Angle', np.nan)):
#                 diff = abs(current_angles['left_shoulder'] - sample['Shoulder_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare elbow angles
#             if 'left_elbow' in current_angles and not pd.isna(sample.get('Elbow_Angle', np.nan)):
#                 diff = abs(current_angles['left_elbow'] - sample['Elbow_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare hip angles
#             if 'left_hip' in current_angles and not pd.isna(sample.get('Hip_Angle', np.nan)):
#                 diff = abs(current_angles['left_hip'] - sample['Hip_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare knee angles
#             if 'left_knee' in current_angles and not pd.isna(sample.get('Knee_Angle', np.nan)):
#                 diff = abs(current_angles['left_knee'] - sample['Knee_Angle'])
#                 score += max(0, 100 - diff)
#                 count += 1
            
#             # Compare ankle angles
#             if 'left_ankle' in current_angles and not pd.isna(sample.get('Ankle_Angle', np.nan)):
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
    
#     def start_camera(self):
#         """Start camera capture"""
#         try:
#             if not self.is_active:
#                 # Try different camera indices
#                 for i in range(3):
#                     self.camera = cv2.VideoCapture(i)
#                     if self.camera.isOpened():
#                         self.is_active = True
#                         return True
#                     self.camera.release()
                
#                 return False
#             return True
#         except Exception as e:
#             print(f"Error starting camera: {e}")
#             return False
    
#     def stop_camera(self):
#         """Stop camera capture"""
#         try:
#             self.is_active = False
#             if self.camera:
#                 self.camera.release()
#                 self.camera = None
#         except Exception as e:
#             print(f"Error stopping camera: {e}")
    
#     def toggle_pause(self):
#         """Toggle pause state"""
#         self.is_paused = not self.is_paused
    
#     def generate_frames(self, exercise_name=None):
#         """Generate video frames with pose detection"""
#         self.current_exercise = exercise_name
        
#         while self.is_active:
#             if self.camera is None:
#                 break
            
#             if self.is_paused:
#                 time.sleep(0.1)
#                 continue
            
#             success, frame = self.camera.read()
#             if not success:
#                 break
            
#             # Flip the frame horizontally for selfie-view
#             frame = cv2.flip(frame, 1)
            
#             # Convert BGR to RGB
#             image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             image.flags.writeable = False
#             results = self.pose.process(image)
            
#             # Draw pose annotations
#             image.flags.writeable = True
#             image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
#             # Extract angles and analyze form
#             current_angles = {}
#             form_feedback = "No pose detected"
#             form_score = 0.0
            
#             if results.pose_landmarks:
#                 current_angles = self.get_body_angles(results.pose_landmarks.landmark)
                
#                 if self.current_exercise and current_angles:
#                     form_feedback, form_score = self.compare_angles(current_angles, self.current_exercise)
                
#                 # Draw pose landmarks
#                 self.mp_drawing.draw_landmarks(
#                     image,
#                     results.pose_landmarks,
#                     self.mp_pose.POSE_CONNECTIONS,
#                     landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
#                 )
            
#             # Add text overlay
#             cv2.putText(image, f"Exercise: {self.current_exercise or 'None'}", (10, 30), 
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#             cv2.putText(image, f"Feedback: {form_feedback}", (10, 60), 
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
#             cv2.putText(image, f"Score: {form_score:.1f}%", (10, 90), 
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
#             # Display current angles
#             y_offset = 120
#             for angle_name, angle_value in current_angles.items():
#                 cv2.putText(image, f"{angle_name}: {angle_value:.1f}°", (10, y_offset), 
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
#                 y_offset += 20
            
#             # Encode frame
#             ret, buffer = cv2.imencode('.jpg', image)
#             if not ret:
#                 continue
            
#             frame_data = buffer.tobytes()
            
#             yield {
#                 'frame': (b'--frame\r\n'
#                          b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n'),
#                 'accuracy': form_score,
#                 'feedback': form_feedback,
#                 'angles': current_angles
#             }
import os
import cv2
import json
import time
import numpy as np
import pandas as pd
from collections import deque
from dataclasses import dataclass
from typing import Dict, Tuple, List, Optional

import mediapipe as mp


# -----------------------------
# Config
# -----------------------------
DATASET_PATH = os.getenv("REHABIT_DATASET", "Dataset/exercise_angles.csv")
ANGLE_COLUMNS = ["Shoulder_Angle", "Elbow_Angle", "Hip_Angle", "Knee_Angle", "Ankle_Angle"]
DEFAULT_TOLERANCE_DEG = 15.0          # base tolerance if std is missing
WEIGHTS = {                           # per-angle contribution to overall score (sum to 1.0)
    "shoulder": 0.20,
    "elbow":    0.20,
    "hip":      0.20,
    "knee":     0.25,
    "ankle":    0.15,
}
SMOOTHING_WINDOW = 5                  # number of frames for moving average
MP_MIN_DET = 0.5
MP_MIN_TRK = 0.5


@dataclass
class AngleTarget:
    mean: float
    tol: float  # tolerance (deg). You get full credit at mean, taper to 0 at mean ± tol


class PoseScorer:
    """
    Loads dataset, builds target angle profiles per exercise,
    and scores current angles against those targets.
    """

    def __init__(self, csv_path: str = DATASET_PATH):
        self.csv_path = csv_path
        self.targets: Dict[str, Dict[str, AngleTarget]] = {}
        self._load_targets()

    def _load_targets(self):
        try:
            df = pd.read_csv(self.csv_path)
        except Exception as e:
            raise RuntimeError(f"Failed to load dataset at {self.csv_path}: {e}")

        if "Label" not in df.columns:
            raise ValueError("Dataset must have a 'Label' column for exercise names.")

        # Build mean & tolerance per exercise per angle column
        for exercise, grp in df.groupby("Label"):
            self.targets[exercise] = {}
            for col, key in zip(ANGLE_COLUMNS,
                                ["shoulder", "elbow", "hip", "knee", "ankle"]):
                if col in grp.columns and grp[col].notna().any():
                    mean = float(grp[col].mean())
                    std = float(grp[col].std()) if grp[col].std() == grp[col].std() else 0.0
                    tol = max(std * 1.5, DEFAULT_TOLERANCE_DEG)  # fallback if std small/NaN
                    self.targets[exercise][key] = AngleTarget(mean=mean, tol=tol)

        if not self.targets:
            raise ValueError("No targets built. Check your dataset contents.")

    def available_exercises(self) -> List[str]:
        return sorted(self.targets.keys())

    def score_angles(self, exercise: str, angles: Dict[str, float]) -> Tuple[float, str]:
        """
        angles: dict with keys in {shoulder, elbow, hip, knee, ankle} as available
        returns: (score_0_100, feedback_string)
        """
        if exercise not in self.targets:
            return 0.0, "Unknown exercise."

        exercise_targets = self.targets[exercise]
        total = 0.0
        used_weights = 0.0
        feedback_bits = []

        for key, target in exercise_targets.items():
            if key not in angles or angles[key] is None:
                feedback_bits.append(f"{key.capitalize()}: not visible")
                continue

            diff = abs(angles[key] - target.mean)
            # piecewise linear scoring per angle
            if diff >= target.tol:
                angle_score = 0.0
                feedback_bits.append(f"{key.capitalize()}: adjust (~{int(diff)}° off)")
            else:
                angle_score = (1.0 - diff / target.tol) * 100.0
                # light feedback if close but not perfect
                if diff > target.tol * 0.5:
                    feedback_bits.append(f"{key.capitalize()}: close (±{int(diff)}°)")
                else:
                    feedback_bits.append(f"{key.capitalize()}: good")

            w = WEIGHTS.get(key, 0.0)
            total += angle_score * w
            used_weights += w

        overall = total / used_weights if used_weights > 0 else 0.0

        # Summarize feedback line
        if overall >= 80:
            headline = "Excellent form!"
        elif overall >= 60:
            headline = "Good form, minor adjustments needed."
        elif overall >= 40:
            headline = "Form needs improvement."
        else:
            headline = "Incorrect form, please correct posture."

        return float(overall), f"{headline} | " + " • ".join(feedback_bits)


class PoseDetector:
    """
    MediaPipe-based angle extraction + optional camera streaming.
    Designed to pair with PoseScorer for dataset-driven scoring.
    """

    def __init__(self, scorer: Optional[PoseScorer] = None):
        self.scorer = scorer or PoseScorer()
        self.mp_pose = mp.solutions.pose
        self._pose = self.mp_pose.Pose(
            min_detection_confidence=MP_MIN_DET,
            min_tracking_confidence=MP_MIN_TRK
        )
        self._draw = mp.solutions.drawing_utils
        self._styles = mp.solutions.drawing_styles

        # Camera state
        self.cap: Optional[cv2.VideoCapture] = None
        self.active = False
        self.paused = False

        # Simple smoothing for each angle channel
        self.buf = {
            "shoulder": deque(maxlen=SMOOTHING_WINDOW),
            "elbow":    deque(maxlen=SMOOTHING_WINDOW),
            "hip":      deque(maxlen=SMOOTHING_WINDOW),
            "knee":     deque(maxlen=SMOOTHING_WINDOW),
            "ankle":    deque(maxlen=SMOOTHING_WINDOW),
        }

    # -----------------------------
    # Geometry & angle helpers
    # -----------------------------
    @staticmethod
    def _angle(a, b, c) -> float:
        """Angle (deg) at point b given 2D points a,b,c in normalized image coords."""
        a = np.array([a.x, a.y])
        b = np.array([b.x, b.y])
        c = np.array([c.x, c.y])

        ab = a - b
        cb = c - b
        dot = np.dot(ab, cb)
        denom = np.linalg.norm(ab) * np.linalg.norm(cb) + 1e-9
        theta = np.arccos(np.clip(dot / denom, -1.0, 1.0))
        deg = np.degrees(theta)
        if deg > 180.0:
            deg = 360.0 - deg
        return float(deg)

    def _extract_raw_angles(self, lm) -> Dict[str, float]:
        P = self.mp_pose.PoseLandmark

        def has(*parts) -> bool:
            return all(lm[p] for p in parts)

        vals = {}

        # Shoulder (avg of left & right shoulder complex)
        s_vals = []
        if has(P.LEFT_ELBOW, P.LEFT_SHOULDER, P.LEFT_HIP):
            s_vals.append(self._angle(lm[P.LEFT_ELBOW], lm[P.LEFT_SHOULDER], lm[P.LEFT_HIP]))
        if has(P.RIGHT_ELBOW, P.RIGHT_SHOULDER, P.RIGHT_HIP):
            s_vals.append(self._angle(lm[P.RIGHT_ELBOW], lm[P.RIGHT_SHOULDER], lm[P.RIGHT_HIP]))
        vals["shoulder"] = float(np.mean(s_vals)) if s_vals else None

        # Elbow (avg of left & right)
        e_vals = []
        if has(P.LEFT_SHOULDER, P.LEFT_ELBOW, P.LEFT_WRIST):
            e_vals.append(self._angle(lm[P.LEFT_SHOULDER], lm[P.LEFT_ELBOW], lm[P.LEFT_WRIST]))
        if has(P.RIGHT_SHOULDER, P.RIGHT_ELBOW, P.RIGHT_WRIST):
            e_vals.append(self._angle(lm[P.RIGHT_SHOULDER], lm[P.RIGHT_ELBOW], lm[P.RIGHT_WRIST]))
        vals["elbow"] = float(np.mean(e_vals)) if e_vals else None

        # Hip (avg of left & right)
        h_vals = []
        if has(P.LEFT_SHOULDER, P.LEFT_HIP, P.LEFT_KNEE):
            h_vals.append(self._angle(lm[P.LEFT_SHOULDER], lm[P.LEFT_HIP], lm[P.LEFT_KNEE]))
        if has(P.RIGHT_SHOULDER, P.RIGHT_HIP, P.RIGHT_KNEE):
            h_vals.append(self._angle(lm[P.RIGHT_SHOULDER], lm[P.RIGHT_HIP], lm[P.RIGHT_KNEE]))
        vals["hip"] = float(np.mean(h_vals)) if h_vals else None

        # Knee (avg of left & right)
        k_vals = []
        if has(P.LEFT_HIP, P.LEFT_KNEE, P.LEFT_ANKLE):
            k_vals.append(self._angle(lm[P.LEFT_HIP], lm[P.LEFT_KNEE], lm[P.LEFT_ANKLE]))
        if has(P.RIGHT_HIP, P.RIGHT_KNEE, P.RIGHT_ANKLE):
            k_vals.append(self._angle(lm[P.RIGHT_HIP], lm[P.RIGHT_KNEE], lm[P.RIGHT_ANKLE]))
        vals["knee"] = float(np.mean(k_vals)) if k_vals else None

        # Ankle (avg of left & right)
        a_vals = []
        if has(P.LEFT_KNEE, P.LEFT_ANKLE, P.LEFT_FOOT_INDEX):
            a_vals.append(self._angle(lm[P.LEFT_KNEE], lm[P.LEFT_ANKLE], lm[P.LEFT_FOOT_INDEX]))
        if has(P.RIGHT_KNEE, P.RIGHT_ANKLE, P.RIGHT_FOOT_INDEX):
            a_vals.append(self._angle(lm[P.RIGHT_KNEE], lm[P.RIGHT_ANKLE], lm[P.RIGHT_FOOT_INDEX]))
        vals["ankle"] = float(np.mean(a_vals)) if a_vals else None

        return vals

    def _smooth(self, angles: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
        out = {}
        for k in self.buf.keys():
            v = angles.get(k)
            if v is not None:
                self.buf[k].append(v)
                out[k] = float(np.mean(self.buf[k]))
            else:
                out[k] = None
        return out

    # -----------------------------
    # Public API (use these in Flask)
    # -----------------------------
    def evaluate_landmarks(self, exercise: str, landmarks) -> Tuple[float, str, Dict[str, float]]:
        """
        Accepts MediaPipe landmarks, returns (score, feedback, smoothed_angles).
        """
        raw = self._extract_raw_angles(landmarks)
        smoothed = self._smooth(raw)
        score, feedback = self.scorer.score_angles(exercise, smoothed)
        return score, feedback, smoothed

    def evaluate_angles(self, exercise: str, angles: Dict[str, float]) -> Tuple[float, str]:
        """
        If you already computed angles on the frontend, use this.
        """
        return self.scorer.score_angles(exercise, angles)

    def available_exercises(self) -> List[str]:
        return self.scorer.available_exercises()

    # -----------------------------
    # Optional camera streaming (for MJPEG / debugging)
    # -----------------------------
    def start_camera(self, index: int = 0) -> bool:
        if self.active:
            return True
        cap = cv2.VideoCapture(index)
        if not cap.isOpened():
            return False
        self.cap = cap
        self.active = True
        return True

    def stop_camera(self):
        self.active = False
        if self.cap:
            self.cap.release()
            self.cap = None

    def toggle_pause(self):
        self.paused = not self.paused

    def generate_frames(self, exercise: Optional[str] = None):
        """
        Yields MJPEG frames + live score/feedback dictionaries.
        Use in a Flask Response(stream_with_context(...)).
        """
        if not self.active or self.cap is None:
            yield None

        while self.active and self.cap:
            if self.paused:
                time.sleep(0.05)
                continue

            ok, frame = self.cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            results = self._pose.process(rgb)

            score, feedback = 0.0, "No pose detected"
            angles = {}

            if results.pose_landmarks:
                # draw
                self._draw.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=self._styles.get_default_pose_landmarks_style()
                )

                score, feedback, angles = self.evaluate_landmarks(
                    exercise or "Unknown", results.pose_landmarks.landmark
                )

            # UI overlays
            cv2.putText(frame, f"Exercise: {exercise or 'None'}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Score: {score:.1f}%", (10, 56),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(frame, feedback[:60], (10, 82),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)

            y = 110
            for k in ["shoulder", "elbow", "hip", "knee", "ankle"]:
                v = angles.get(k)
                if v is not None:
                    cv2.putText(frame, f"{k.capitalize()}: {v:.1f}°", (10, y),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
                    y += 18

            # encode as JPEG
            ok, buf = cv2.imencode(".jpg", frame)
            if not ok:
                continue

            payload = buf.tobytes()
            yield {
                "frame": (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + payload + b"\r\n"
                ),
                "accuracy": float(score),
                "feedback": feedback,
                "angles": angles,
            }