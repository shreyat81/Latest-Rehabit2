from models import db, User, Achievement
from database import init_database

def seed_database():
    """Seed database with sample data"""
    # Initialize database structure
    init_database()
    
    # Check if users already exist
    if User.query.count() > 0:
        print("Database already seeded")
        return
    
    # Create sample doctor
    doctor = User(
        name="Dr. Sarah Johnson",
        email="doctor@rehabit.com",
        role="doctor"
    )
    doctor.set_password("doctor123")
    db.session.add(doctor)
    
    # Create sample patient
    patient = User(
        name="John Smith",
        email="patient@rehabit.com", 
        role="patient",
        points=250,
        streak=3
    )
    patient.set_password("patient123")
    db.session.add(patient)
    
    # Create another sample patient
    patient2 = User(
        name="Emma Wilson",
        email="emma@rehabit.com",
        role="patient", 
        points=750,
        streak=7
    )
    patient2.set_password("patient123")
    db.session.add(patient2)
    
    try:
        db.session.commit()
        print("Database seeded successfully!")
        print("Doctor login: doctor@rehabit.com / doctor123")
        print("Patient login: patient@rehabit.com / patient123")
        print("Patient 2 login: emma@rehabit.com / patient123")
    except Exception as e:
        db.session.rollback()
        print(f"Error seeding database: {e}")

if __name__ == "__main__":
    from app import app
    with app.app_context():
        seed_database()
