# from models import db, User, Achievement
# from werkzeug.security import generate_password_hash

# def create_default_achievements():
#     """Create default achievements"""
#     achievements = [
#         {
#             'name': 'First Steps',
#             'description': 'Complete your first exercise session',
#             'points_required': 50,
#             'badge_color': 'bronze',
#             'icon': 'trophy'
#         },
#         {
#             'name': 'Consistency Champion',
#             'description': 'Maintain a 7-day exercise streak',
#             'points_required': 500,
#             'badge_color': 'bronze',
#             'icon': 'flame'
#         },
#         {
#             'name': 'Rising Star',
#             'description': 'Reach 1,000 points',
#             'points_required': 1000,
#             'badge_color': 'bronze',
#             'icon': 'star'
#         },
#         {
#             'name': 'Dedicated Healer',
#             'description': 'Reach 5,000 points',
#             'points_required': 5000,
#             'badge_color': 'silver',
#             'icon': 'heart'
#         },
#         {
#             'name': 'Recovery Master',
#             'description': 'Reach 10,000 points',
#             'points_required': 10000,
#             'badge_color': 'gold',
#             'icon': 'crown'
#         },
#         {
#             'name': 'Perfect Form',
#             'description': 'Achieve 90%+ accuracy in 10 sessions',
#             'points_required': 2000,
#             'badge_color': 'silver',
#             'icon': 'target'
#         },
#         {
#             'name': 'Marathon Performer',
#             'description': 'Complete 50 exercise sessions',
#             'points_required': 3000,
#             'badge_color': 'silver',
#             'icon': 'medal'
#         }
#     ]
    
#     for achievement_data in achievements:
#         existing = Achievement.query.filter_by(name=achievement_data['name']).first()
#         if not existing:
#             achievement = Achievement(**achievement_data)
#             db.session.add(achievement)
    
#     db.session.commit()

# def init_database():
#     """Initialize database with default data"""
#     db.create_all()
#     create_default_achievements()
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite for local dev (can be swapped to PostgreSQL/MySQL later)
DATABASE_URL = "sqlite:///./rehabit.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()