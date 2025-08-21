from flask_socketio import emit

class WebSocketHandler:
    def __init__(self, socketio):
        self.socketio = socketio
    
    def emit_session_started(self, patient_id, exercise_name):
        """Emit when exercise session starts"""
        self.socketio.emit('session_started', {
            'patient_id': patient_id,
            'exercise_name': exercise_name,
            'timestamp': self._get_timestamp()
        }, room=f'patient_{patient_id}')
        
        # Notify doctors monitoring this patient
        self.socketio.emit('patient_session_started', {
            'patient_id': patient_id,
            'exercise_name': exercise_name,
            'timestamp': self._get_timestamp()
        }, room=f'doctor_monitoring_{patient_id}')
    
    def emit_session_completed(self, patient_id, session_id):
        """Emit when exercise session completes"""
        self.socketio.emit('session_completed', {
            'patient_id': patient_id,
            'session_id': session_id,
            'timestamp': self._get_timestamp()
        }, room=f'patient_{patient_id}')
        
        # Notify doctors
        self.socketio.emit('patient_session_completed', {
            'patient_id': patient_id,
            'session_id': session_id,
            'timestamp': self._get_timestamp()
        }, room=f'doctor_monitoring_{patient_id}')
    
    def emit_exercise_feedback(self, patient_id, accuracy, feedback):
        """Emit real-time exercise feedback"""
        self.socketio.emit('exercise_feedback', {
            'patient_id': patient_id,
            'accuracy': accuracy,
            'feedback': feedback,
            'timestamp': self._get_timestamp()
        }, room=f'patient_{patient_id}')
        
        # Also emit to doctors monitoring
        self.socketio.emit('patient_exercise_feedback', {
            'patient_id': patient_id,
            'accuracy': accuracy,
            'feedback': feedback,
            'timestamp': self._get_timestamp()
        }, room=f'doctor_monitoring_{patient_id}')
    
    def emit_therapy_plan_updated(self, patient_id, plan_id):
        """Emit when therapy plan is updated"""
        self.socketio.emit('therapy_plan_updated', {
            'patient_id': patient_id,
            'plan_id': plan_id,
            'timestamp': self._get_timestamp()
        }, room=f'patient_{patient_id}')
    
    def emit_achievement_unlocked(self, patient_id, achievement_id):
        """Emit when patient unlocks achievement"""
        self.socketio.emit('achievement_unlocked', {
            'patient_id': patient_id,
            'achievement_id': achievement_id,
            'timestamp': self._get_timestamp()
        }, room=f'patient_{patient_id}')
    
    def _get_timestamp(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.utcnow().isoformat()
