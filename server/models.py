# from flask_sqlalchemy import SQLAlchemy
# from datetime import datetime
# from werkzeug.security import generate_password_hash, check_password_hash
# import json

# db = SQLAlchemy()

# def init_db(app):
#     db.init_app(app)

# class User(db.Model):
#     __tablename__ = 'users'
    
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=False)
#     role = db.Column(db.String(20), nullable=False)  # 'patient' or 'doctor'
#     password_hash = db.Column(db.String(255), nullable=False)
#     points = db.Column(db.Integer, default=0)
#     streak = db.Column(db.Integer, default=0)
#     last_login = db.Column(db.DateTime, default=datetime.utcnow)
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     # Relationships
#     exercise_sessions = db.relationship('ExerciseSession', backref='patient', lazy=True)
#     therapy_plans_as_patient = db.relationship('TherapyPlan', foreign_keys='TherapyPlan.patient_id', backref='patient', lazy=True)
#     therapy_plans_as_doctor = db.relationship('TherapyPlan', foreign_keys='TherapyPlan.doctor_id', backref='doctor', lazy=True)
#     reward_history = db.relationship('RewardHistory', backref='patient', lazy=True)
    
#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)
    
#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'name': self.name,
#             'email': self.email,
#             'role': self.role,
#             'points': self.points,
#             'streak': self.streak,
#             'last_login': self.last_login.isoformat() if self.last_login else None,
#             'created_at': self.created_at.isoformat()
#         }

# class ExerciseSession(db.Model):
#     __tablename__ = 'exercise_sessions'
    
#     id = db.Column(db.Integer, primary_key=True)
#     patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
#     exercise_name = db.Column(db.String(100), nullable=False)
#     start_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
#     end_time = db.Column(db.DateTime)
#     reps = db.Column(db.Integer, default=0)
#     accuracy_score = db.Column(db.Float, default=0.0)  # 0-100
#     notes = db.Column(db.Text)
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'patient_id': self.patient_id,
#             'exercise_name': self.exercise_name,
#             'start_time': self.start_time.isoformat(),
#             'end_time': self.end_time.isoformat() if self.end_time else None,
#             'reps': self.reps,
#             'accuracy_score': self.accuracy_score,
#             'notes': self.notes,
#             'created_at': self.created_at.isoformat()
#         }

# class TherapyPlan(db.Model):
#     __tablename__ = 'therapy_plans'
    
#     id = db.Column(db.Integer, primary_key=True)
#     doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
#     patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
#     title = db.Column(db.String(200), nullable=False)
#     description = db.Column(db.Text)
#     target_exercises = db.Column(db.Text)  # JSON string of exercise list
#     is_active = db.Column(db.Boolean, default=True)
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     def get_target_exercises(self):
#         try:
#             return json.loads(self.target_exercises) if self.target_exercises else []
#         except:
#             return []
    
#     def set_target_exercises(self, exercises):
#         self.target_exercises = json.dumps(exercises)
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'doctor_id': self.doctor_id,
#             'patient_id': self.patient_id,
#             'title': self.title,
#             'description': self.description,
#             'target_exercises': self.get_target_exercises(),
#             'is_active': self.is_active,
#             'created_at': self.created_at.isoformat(),
#             'updated_at': self.updated_at.isoformat()
#         }

# class RewardHistory(db.Model):
#     __tablename__ = 'reward_history'
    
#     id = db.Column(db.Integer, primary_key=True)
#     patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
#     delta_points = db.Column(db.Integer, nullable=False)
#     reason = db.Column(db.String(200), nullable=False)
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'patient_id': self.patient_id,
#             'delta_points': self.delta_points,
#             'reason': self.reason,
#             'timestamp': self.timestamp.isoformat()
#         }

# class Achievement(db.Model):
#     __tablename__ = 'achievements'
    
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     description = db.Column(db.String(200))
#     points_required = db.Column(db.Integer, nullable=False)
#     badge_color = db.Column(db.String(20), default='bronze')  # bronze, silver, gold
#     icon = db.Column(db.String(50))
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'name': self.name,
#             'description': self.description,
#             'points_required': self.points_required,
#             'badge_color': self.badge_color,
#             'icon': self.icon
#         }

# class UserAchievement(db.Model):
#     __tablename__ = 'user_achievements'
    
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
#     achievement_id = db.Column(db.Integer, db.ForeignKey('achievements.id'), nullable=False)
#     earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     # Relationships
#     user = db.relationship('User', backref='achievements')
#     achievement = db.relationship('Achievement', backref='users')
    
#     def to_dict(self):
#         return {
#             'id': self.id,
#             'user_id': self.user_id,
#             'achievement_id': self.achievement_id,
#             'earned_at': self.earned_at.isoformat(),
#             'achievement': self.achievement.to_dict() if self.achievement else None
#         }
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
from database import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    total_points = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    last_exercise_date = Column(DateTime, default=None)

    # Relationships
    exercises = relationship("ExerciseRecord", back_populates="patient")

    @property
    def medal(self):
        if self.total_points >= 1500:
            return "Gold"
        elif self.total_points >= 1000:
            return "Silver"
        elif self.total_points >= 500:
            return "Bronze"
        return "No Medal"

    @property
    def streak_title(self):
        if self.streak_days >= 7:
            return "Consistency Champion"
        return "Keep Going"


class ExerciseRecord(Base):
    __tablename__ = "exercise_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    exercise_name = Column(String, nullable=False)
    accuracy = Column(Float, nullable=False)
    feedback = Column(String, nullable=True)
    points_earned = Column(Integer, default=50)
    timestamp = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="exercises")