from flask import Blueprint, request, jsonify
from models import db, User, ExerciseSession, TherapyPlan, RewardHistory, Achievement, UserAchievement
from auth import require_auth, require_role
from datetime import datetime, timedelta
import json

api_bp = Blueprint('api', __name__)

@api_bp.route('/patient/dashboard/<int:patient_id>', methods=['GET'])
@require_auth
def get_patient_dashboard(patient_id):
    """Get patient dashboard data"""
    try:
        patient = User.query.get(patient_id)
        if not patient or patient.role != 'patient':
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get recent sessions
        recent_sessions = ExerciseSession.query.filter_by(patient_id=patient_id)\
            .order_by(ExerciseSession.created_at.desc())\
            .limit(10).all()
        
        # Get active therapy plans
        therapy_plans = TherapyPlan.query.filter_by(patient_id=patient_id, is_active=True).all()
        
        # Get today's completed exercises
        today = datetime.utcnow().date()
        today_sessions = ExerciseSession.query.filter(
            ExerciseSession.patient_id == patient_id,
            db.func.date(ExerciseSession.created_at) == today
        ).all()
        
        # Calculate progress stats
        total_sessions = ExerciseSession.query.filter_by(patient_id=patient_id).count()
        avg_accuracy = db.session.query(db.func.avg(ExerciseSession.accuracy_score))\
            .filter_by(patient_id=patient_id).scalar() or 0
        
        return jsonify({
            'patient': patient.to_dict(),
            'recent_sessions': [session.to_dict() for session in recent_sessions],
            'therapy_plans': [plan.to_dict() for plan in therapy_plans],
            'today_sessions': [session.to_dict() for session in today_sessions],
            'stats': {
                'total_sessions': total_sessions,
                'average_accuracy': round(avg_accuracy, 1),
                'today_completed': len(today_sessions)
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/session/submit', methods=['POST'])
@require_auth
def submit_session():
    """Submit completed exercise session"""
    try:
        data = request.get_json()
        
        session = ExerciseSession(
            patient_id=data['patient_id'],
            exercise_name=data['exercise_name'],
            start_time=datetime.fromisoformat(data['start_time']),
            end_time=datetime.utcnow(),
            reps=data.get('reps', 0),
            accuracy_score=data.get('accuracy_score', 0.0),
            notes=data.get('notes', '')
        )
        
        db.session.add(session)
        
        # Award points based on accuracy
        patient = User.query.get(data['patient_id'])
        if patient:
            points_earned = int(50 * (session.accuracy_score / 100))
            patient.points += points_earned
            
            # Record reward
            reward = RewardHistory(
                patient_id=patient.id,
                delta_points=points_earned,
                reason=f"Completed {session.exercise_name} with {session.accuracy_score:.1f}% accuracy"
            )
            db.session.add(reward)
            
            # Check for achievement unlocks
            check_achievements(patient)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Session submitted successfully',
            'session': session.to_dict(),
            'points_earned': points_earned
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

def check_achievements(patient):
    """Check and award achievements"""
    achievements = Achievement.query.all()
    
    for achievement in achievements:
        # Check if already earned
        existing = UserAchievement.query.filter_by(
            user_id=patient.id,
            achievement_id=achievement.id
        ).first()
        
        if not existing and patient.points >= achievement.points_required:
            user_achievement = UserAchievement(
                user_id=patient.id,
                achievement_id=achievement.id
            )
            db.session.add(user_achievement)

@api_bp.route('/doctor/patients', methods=['GET'])
@require_auth
@require_role('doctor')
def get_doctor_patients():
    """Get patients assigned to doctor"""
    try:
        doctor_id = request.current_user.id
        
        # Get patients with active therapy plans from this doctor
        patients = db.session.query(User)\
            .join(TherapyPlan, User.id == TherapyPlan.patient_id)\
            .filter(TherapyPlan.doctor_id == doctor_id, TherapyPlan.is_active == True)\
            .distinct().all()
        
        patient_data = []
        for patient in patients:
            # Get latest session
            latest_session = ExerciseSession.query.filter_by(patient_id=patient.id)\
                .order_by(ExerciseSession.created_at.desc()).first()
            
            # Calculate progress percentage
            total_sessions = ExerciseSession.query.filter_by(patient_id=patient.id).count()
            
            patient_data.append({
                **patient.to_dict(),
                'latest_session': latest_session.to_dict() if latest_session else None,
                'total_sessions': total_sessions,
                'progress_percentage': min(100, total_sessions * 10)  # Simple progress calculation
            })
        
        return jsonify({'patients': patient_data})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/doctor/patient/<int:patient_id>', methods=['GET'])
@require_auth
@require_role('doctor')
def get_patient_details(patient_id):
    """Get detailed patient information for doctor"""
    try:
        patient = User.query.get(patient_id)
        if not patient or patient.role != 'patient':
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get all sessions
        sessions = ExerciseSession.query.filter_by(patient_id=patient_id)\
            .order_by(ExerciseSession.created_at.desc()).all()
        
        # Get therapy plans
        therapy_plans = TherapyPlan.query.filter_by(patient_id=patient_id).all()
        
        # Calculate weekly accuracy
        week_ago = datetime.utcnow() - timedelta(days=7)
        weekly_sessions = ExerciseSession.query.filter(
            ExerciseSession.patient_id == patient_id,
            ExerciseSession.created_at >= week_ago
        ).all()
        
        weekly_accuracy = []
        for i in range(7):
            day = week_ago + timedelta(days=i)
            day_sessions = [s for s in weekly_sessions if s.created_at.date() == day.date()]
            avg_accuracy = sum(s.accuracy_score for s in day_sessions) / len(day_sessions) if day_sessions else 0
            weekly_accuracy.append({
                'date': day.date().isoformat(),
                'accuracy': round(avg_accuracy, 1),
                'sessions': len(day_sessions)
            })
        
        return jsonify({
            'patient': patient.to_dict(),
            'sessions': [session.to_dict() for session in sessions],
            'therapy_plans': [plan.to_dict() for plan in therapy_plans],
            'weekly_accuracy': weekly_accuracy
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/therapy-plan', methods=['POST'])
@require_auth
@require_role('doctor')
def create_therapy_plan():
    """Create new therapy plan"""
    try:
        data = request.get_json()
        
        plan = TherapyPlan(
            doctor_id=request.current_user.id,
            patient_id=data['patient_id'],
            title=data['title'],
            description=data.get('description', ''),
            target_exercises=json.dumps(data.get('target_exercises', []))
        )
        
        db.session.add(plan)
        db.session.commit()
        
        return jsonify({
            'message': 'Therapy plan created successfully',
            'plan': plan.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/therapy-plan/<int:plan_id>', methods=['PUT'])
@require_auth
@require_role('doctor')
def update_therapy_plan(plan_id):
    """Update therapy plan"""
    try:
        plan = TherapyPlan.query.get(plan_id)
        if not plan:
            return jsonify({'error': 'Therapy plan not found'}), 404
        
        if plan.doctor_id != request.current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        plan.title = data.get('title', plan.title)
        plan.description = data.get('description', plan.description)
        if 'target_exercises' in data:
            plan.target_exercises = json.dumps(data['target_exercises'])
        plan.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Therapy plan updated successfully',
            'plan': plan.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api_bp.route('/patient/<int:patient_id>/rewards', methods=['GET'])
@require_auth
def get_patient_rewards(patient_id):
    """Get patient rewards and achievements"""
    try:
        patient = User.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Get reward history
        rewards = RewardHistory.query.filter_by(patient_id=patient_id)\
            .order_by(RewardHistory.timestamp.desc()).all()
        
        # Get earned achievements
        earned_achievements = db.session.query(UserAchievement, Achievement)\
            .join(Achievement)\
            .filter(UserAchievement.user_id == patient_id)\
            .all()
        
        # Get all achievements for progress tracking
        all_achievements = Achievement.query.order_by(Achievement.points_required).all()
        
        # Calculate next achievement
        next_achievement = None
        for achievement in all_achievements:
            if patient.points < achievement.points_required:
                next_achievement = achievement
                break
        
        return jsonify({
            'total_points': patient.points,
            'current_streak': patient.streak,
            'rewards': [reward.to_dict() for reward in rewards],
            'earned_achievements': [
                {**ua.to_dict(), 'achievement': achievement.to_dict()}
                for ua, achievement in earned_achievements
            ],
            'all_achievements': [achievement.to_dict() for achievement in all_achievements],
            'next_achievement': next_achievement.to_dict() if next_achievement else None
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/progress/<int:patient_id>', methods=['GET'])
@require_auth
def get_patient_progress(patient_id):
    """Get patient progress data for charts"""
    try:
        # Get sessions from last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        sessions = ExerciseSession.query.filter(
            ExerciseSession.patient_id == patient_id,
            ExerciseSession.created_at >= thirty_days_ago
        ).order_by(ExerciseSession.created_at).all()
        
        # Group by date
        daily_progress = {}
        for session in sessions:
            date_key = session.created_at.date().isoformat()
            if date_key not in daily_progress:
                daily_progress[date_key] = {
                    'date': date_key,
                    'sessions': 0,
                    'total_accuracy': 0,
                    'exercises': set()
                }
            
            daily_progress[date_key]['sessions'] += 1
            daily_progress[date_key]['total_accuracy'] += session.accuracy_score
            daily_progress[date_key]['exercises'].add(session.exercise_name)
        
        # Calculate averages
        for date_data in daily_progress.values():
            date_data['average_accuracy'] = round(
                date_data['total_accuracy'] / date_data['sessions'], 1
            )
            date_data['unique_exercises'] = len(date_data['exercises'])
            del date_data['total_accuracy']
            del date_data['exercises']
        
        # Convert to list sorted by date
        progress_data = sorted(daily_progress.values(), key=lambda x: x['date'])
        
        return jsonify({
            'daily_progress': progress_data,
            'total_sessions': len(sessions),
            'average_accuracy': round(sum(s.accuracy_score for s in sessions) / len(sessions), 1) if sessions else 0
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
