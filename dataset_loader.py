import pandas as pd
import os

def load_exercise_data():
    """Load exercise dataset from CSV file"""
    try:
        # Try to load combined dataset first, fallback to original
        dataset_path = os.path.join('Dataset', 'exercise_angles.csv')
        
        if os.path.exists(dataset_path):
            df = pd.read_csv(dataset_path)
            print(f"Loaded exercise dataset from {dataset_path} with {len(df)} samples")
            return df
        else:
            # Create a basic dataset if file doesn't exist
            print("Dataset file not found, creating basic exercise data")
            return create_basic_dataset()
            
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return create_basic_dataset()

def create_basic_dataset():
    """Create a basic exercise dataset for demonstration"""
    # Basic exercise data with approximate angles
    data = [
        {'Label': 'Push-up', 'Shoulder_Angle': 90, 'Elbow_Angle': 90, 'Hip_Angle': 180, 'Knee_Angle': 180, 'Ankle_Angle': 90},
        {'Label': 'Push-up', 'Shoulder_Angle': 95, 'Elbow_Angle': 85, 'Hip_Angle': 175, 'Knee_Angle': 175, 'Ankle_Angle': 95},
        {'Label': 'Squat', 'Shoulder_Angle': 180, 'Elbow_Angle': 180, 'Hip_Angle': 90, 'Knee_Angle': 90, 'Ankle_Angle': 90},
        {'Label': 'Squat', 'Shoulder_Angle': 175, 'Elbow_Angle': 175, 'Hip_Angle': 85, 'Knee_Angle': 95, 'Ankle_Angle': 85},
        {'Label': 'Jumping Jacks', 'Shoulder_Angle': 180, 'Elbow_Angle': 180, 'Hip_Angle': 180, 'Knee_Angle': 180, 'Ankle_Angle': 90},
        {'Label': 'Jumping Jacks', 'Shoulder_Angle': 175, 'Elbow_Angle': 175, 'Hip_Angle': 175, 'Knee_Angle': 175, 'Ankle_Angle': 85},
        {'Label': 'Plank', 'Shoulder_Angle': 90, 'Elbow_Angle': 90, 'Hip_Angle': 180, 'Knee_Angle': 180, 'Ankle_Angle': 90},
        {'Label': 'Plank', 'Shoulder_Angle': 85, 'Elbow_Angle': 95, 'Hip_Angle': 175, 'Knee_Angle': 175, 'Ankle_Angle': 85},
    ]
    
    return pd.DataFrame(data)
