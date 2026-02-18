import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_crisis_commanders_dataset():
    np.random.seed(42)
    random.seed(42)
    
    # 500 Users for 1 week (Feb 17-23, 2026)
    start_date = datetime(2026, 2, 17)
    users = [f"U{user:03d}" for user in range(1, 19)]
    
    print("🔄 Generating 200 users × 7 days = 250K+ sessions...")
    
    all_data = []
    total_sessions = 0
    
    # App definitions with realistic distraction weights
    apps = {
        'com.google.android.apps.classroom': {'category': 'Education', 'weight': 0.05},
        'com.whatsapp': {'category': 'Communication', 'weight': 0.75},
        'com.instagram.android': {'category': 'Social', 'weight': 0.90},
        'com.pubg.imobile': {'category': 'Gaming', 'weight': 0.95},
        'com.tiktok.musically': {'category': 'Entertainment', 'weight': 0.92},
        'com.google.android.calculator': {'category': 'Productivity', 'weight': 0.10},
        'com.google.android.chrome': {'category': 'Browser', 'weight': 0.40},
        'com.facebook.katana': {'category': 'Social', 'weight': 0.85},
        'com.snapchat.android': {'category': 'Social', 'weight': 0.88},
        'com.microsoft.office.outlook': {'category': 'Productivity', 'weight': 0.15},
        'com.notion.notion': {'category': 'Productivity', 'weight': 0.12}
    }
    
    session_id = 1
    
    for user_id in users:
        # User behavior profile (different distraction levels)
        user_profile = random.choices(['Focused', 'Average', 'Distracted', 'Addicted'], 
                                     weights=[0.2, 0.4, 0.3, 0.1])[0]
        
        for day_offset in range(7):  # Mon-Sun
            date_obj = start_date + timedelta(days=day_offset)
            date_str = date_obj.strftime('%Y-%m-%d')
            day_name = date_obj.strftime('%A')
            
            # Sessions per day based on user profile
            sessions_per_day = {
                'Focused': random.randint(30, 50),
                'Average': random.randint(50, 80),
                'Distracted': random.randint(80, 120),
                'Addicted': random.randint(120, 180)
            }[user_profile]
            
            for session_num in range(sessions_per_day):
                # App selection biased by user profile
                app_probs = {k: v['weight'] * (1.5 if user_profile in ['Distracted', 'Addicted'] else 1.0) 
                           for k, v in apps.items()}
                app = random.choices(list(apps.keys()), weights=list(app_probs.values()))[0]
                app_info = apps[app]
                
                # Session timing (7am-11pm)
                hour = random.randint(7, 23)
                minute = random.choice([0, 15, 30, 45])
                session_start = date_obj.replace(hour=hour, minute=minute, second=0)
                duration = random.randint(30, 3600)  # 30s to 1hr
                session_end = session_start + timedelta(seconds=duration)
                
                row = {
                    'user_id': user_id,
                    'date': date_str,
                    'day_of_week': day_name,
                    'session_id': f"SESS{session_id:08d}",
                    'app_package_name': app,
                    'app_category': app_info['category'],
                    'session_start_timestamp': session_start.strftime('%H:%M:%S'),
                    'session_end_timestamp': session_end.strftime('%H:%M:%S'),
                    'duration_seconds': duration,
                    'screen_on_before': random.choices([0, 1], weights=[0.3, 0.7])[0],
                    'unlock_triggered': random.choices([0, 1], weights=[0.6, 0.4])[0],
                    'notification_triggered': random.choices([0, 1], weights=[0.75, 0.25])[0],
                    'hour_of_day': session_start.hour,
                    'is_night': 1 if session_start.hour >= 22 or session_start.hour <= 6 else 0,
                    
                    # Enhanced behavioral metrics
                    'battery_drain_pct': round(np.clip(np.random.normal(1.5, 2.0), 0.1, 10.0), 2),
                    'app_switches_during_session': random.randint(0, max(0, int(duration/60 * 0.8))),
                    'scroll_distance_px': random.randint(0, int(duration * 50)),
                    'tap_count': random.randint(0, int(duration * 8)),
                    'avg_session_length_prev': round(np.clip(np.random.normal(25, 10), 5, 120), 1),
                    'return_rate': round(np.clip(np.random.normal(0.6, 0.2), 0.1, 1.0), 2),
                    'first_app_today': random.choices([0, 1], weights=[0.95, 0.05])[0],
                    'consecutive_distraction_sessions': random.randint(0, 8),
                    'motion_variance': round(np.random.normal(1.2, 0.8), 2),
                    'brightness_level': random.randint(20, 100),
                    
                    # Calculated scores
                    'distraction_category_score': app_info['weight'],
                    'user_profile': user_profile
                }
                
                # Distraction Score Calculation
                score = (
                    row['distraction_category_score'] * 0.35 +
                    (row['app_switches_during_session'] / 30.0) * 0.15 +
                    (row['tap_count'] / 600.0) * 0.12 +
                    (row['scroll_distance_px'] / 12000.0) * 0.08 +
                    row['notification_triggered'] * 0.07 +
                    row['unlock_triggered'] * 0.06 +
                    row['is_night'] * 0.05 +
                    row['consecutive_distraction_sessions'] * 0.04 +
                    (row['motion_variance'] / 3.0) * 0.03 +
                    ((100 - row['brightness_level']) / 100) * 0.02
                )
                
                row['distraction_score'] = round(min(100, max(0, score * 100)), 1)
                
                # Final label
                if row['distraction_score'] <= 25:
                    row['final_label'] = 'Normal'
                elif row['distraction_score'] <= 60:
                    row['final_label'] = 'Moderate'
                elif row['distraction_score'] <= 85:
                    row['final_label'] = 'High'
                else:
                    row['final_label'] = 'Crisis'
                
                all_data.append(row)
                session_id += 1
                total_sessions += 1
    
    # Create DataFrame and save
    df = pd.DataFrame(all_data)
    filename = 'crisis_commanders_200_users_1_week.csv'
    df.to_csv(filename, index=False)
    
    print(f"\n✅ SUCCESS! Generated {total_sessions:,} sessions")
    print(f"📁 Saved to: {filename}")
    print(f"📊 Dataset shape: {df.shape}")
    
    # Summary statistics
    print("\n📈 SUMMARY BY LABEL:")
    summary = df.groupby('final_label')['distraction_score'].agg(['count', 'mean', 'max']).round(2)
    print(summary)
    
    print("\n👥 USERS BY BEHAVIOR PROFILE:")
    profile_summary = df['user_profile'].value_counts()
    print(profile_summary)
    
    print("\n🎯 READY FOR ML TRAINING + Z-SCORE ANALYSIS!")
    return df

# EXECUTE
if __name__ == "__main__":
    dataset = generate_crisis_commanders_dataset()
