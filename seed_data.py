from app import app, db
from models import User, TherapyPlan, RewardHistory
from werkzeug.security import generate_password_hash
import json

def seed_database():
    """Seed the database with initial data"""
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create doctor user
        doctor = User(
            name="Dr. Sarah Johnson",
            email="doctor@rehabit.com",
            role="doctor",
            password_hash=generate_password_hash("doctor123"),
            points=0,
            streak=0
        )
        
        # Create patient user
        patient = User(
            name="John Smith",
            email="patient@rehabit.com",
            role="patient",
            password_hash=generate_password_hash("patient123"),
            points=150,
            streak=5
        )
        
        db.session.add(doctor)
        db.session.add(patient)
        db.session.commit()
        
        # Create sample therapy plan
        therapy_plan = TherapyPlan(
            doctor_id=doctor.id,
            patient_id=patient.id,
            title="Lower Body Recovery Plan",
            description="Focus on strengthening leg muscles and improving mobility",
            target_exercises=json.dumps(["Squat", "Push-up", "Plank"])
        )
        
        db.session.add(therapy_plan)
        
        # Create sample reward history
        reward1 = RewardHistory(
            patient_id=patient.id,
            delta_points=50,
            reason="Completed Push-up exercise",
        )
        
        reward2 = RewardHistory(
            patient_id=patient.id,
            delta_points=40,
            reason="Completed Squat exercise",
        )
        
        reward3 = RewardHistory(
            patient_id=patient.id,
            delta_points=60,
            reason="Daily login streak bonus",
        )
        
        db.session.add_all([reward1, reward2, reward3])
        db.session.commit()
        
        print("Database seeded successfully!")
        print("Doctor login: doctor@rehabit.com / doctor123")
        print("Patient login: patient@rehabit.com / patient123")

if __name__ == '__main__':
    seed_database()
