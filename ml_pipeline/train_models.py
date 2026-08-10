"""
Train ML models for predictive maintenance using NASA C-MAPSS dataset.
Builds three models: Anomaly Detection, RUL Prediction, and Failure Classification.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
import joblib
import os
from pathlib import Path

# Set paths
DATA_DIR = Path(__file__).parent.parent / "data" / "raw"
MODEL_DIR = Path(__file__).parent / "models"
MODEL_DIR.mkdir(exist_ok=True)

print("Starting ML model training process...")
print(f"Data directory: {DATA_DIR}")
print(f"Model directory: {MODEL_DIR}")

# Load C-MAPSS data
print("\nLoading NASA C-MAPSS dataset...")
train_data = pd.read_csv(DATA_DIR / "train_FD001.txt", sep=" ", header=None)
test_data = pd.read_csv(DATA_DIR / "test_FD001.txt", sep=" ", header=None)
rul_data = pd.read_csv(DATA_DIR / "RUL_FD001.txt", sep=" ", header=None, names=['RUL'])

# Clean column names (remove extra spaces)
train_data = train_data.loc[:, ~train_data.columns.duplicated()]
test_data = test_data.loc[:, ~test_data.columns.duplicated()]

# Check actual column count
print(f"Train data columns: {train_data.shape[1]}")
print(f"Test data columns: {test_data.shape[1]}")
print(f"RUL data columns: {rul_data.shape[1]}")

# Set column names (adjust based on actual column count)
num_cols = train_data.shape[1]
num_sensors = num_cols - 2 - 3  # engine_id, time_cycle (2) + settings (3)

columns = ['engine_id', 'time_cycle'] + [f'setting_{i}' for i in range(1, 4)] + [f'sensor_{i}' for i in range(1, num_sensors + 1)]

train_data.columns = columns
test_data.columns = columns

print(f"Training data shape: {train_data.shape}")
print(f"Test data shape: {test_data.shape}")
print(f"RUL data shape: {rul_data.shape}")

# Feature selection (select most important sensors)
sensor_cols = [f'sensor_{i}' for i in range(1, 23)]  # Adjust based on actual sensor count
setting_cols = [f'setting_{i}' for i in range(1, 4)]
feature_cols = setting_cols + sensor_cols

# Remove sensors with no variance or high correlation
if 'sensor_21' in train_data.columns:
    important_sensors = ['sensor_2', 'sensor_3', 'sensor_4', 'sensor_7', 'sensor_8', 
                         'sensor_9', 'sensor_11', 'sensor_12', 'sensor_13', 'sensor_14',
                         'sensor_15', 'sensor_17', 'sensor_20', 'sensor_21']
else:
    # Use available sensors
    available_sensors = [col for col in train_data.columns if 'sensor' in col]
    important_sensors = available_sensors[:14]  # Take first 14 sensors
    
feature_cols = setting_cols + important_sensors

print(f"\nSelected features: {len(feature_cols)}")
print(f"Features: {feature_cols}")

# Prepare data for training
X_train = train_data[feature_cols].fillna(0)

# Calculate RUL for each engine
max_cycles = train_data.groupby('engine_id')['time_cycle'].max()
train_data['RUL'] = train_data['engine_id'].map(max_cycles) - train_data['time_cycle']
y_train_rul = train_data['RUL']

# Create anomaly labels (last 20% of cycles considered anomalous)
train_data['anomaly'] = 0
for engine_id in train_data['engine_id'].unique():
    engine_data = train_data[train_data['engine_id'] == engine_id]
    max_cycle = engine_data['time_cycle'].max()
    threshold = int(max_cycle * 0.8)
    train_data.loc[(train_data['engine_id'] == engine_id) & (train_data['time_cycle'] > threshold), 'anomaly'] = 1

y_train_anomaly = train_data['anomaly']

# Scale features
print("\nScaling features...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)

# 1. Anomaly Detection Model (Isolation Forest)
print("\n" + "="*50)
print("Training Anomaly Detection Model (Isolation Forest)...")
print("="*50)

anomaly_model = IsolationForest(
    n_estimators=100,
    contamination=0.1,
    random_state=42,
    n_jobs=-1
)

anomaly_model.fit(X_train_scaled)
print("Anomaly detection model trained successfully")

# Save anomaly model
joblib.dump(anomaly_model, MODEL_DIR / "anomaly_detector_isolation_forest.pkl")
joblib.dump(scaler, MODEL_DIR / "feature_scaler.pkl")
print("Anomaly model saved to:", MODEL_DIR / "anomaly_detector_isolation_forest.pkl")

# 2. RUL Prediction Model (Random Forest for now, can be upgraded to XGBoost)
print("\n" + "="*50)
print("Training RUL Prediction Model (Random Forest)...")
print("="*50)

# Prepare RUL training data
rul_train_data = []
for engine_id in train_data['engine_id'].unique():
    engine_data = train_data[train_data['engine_id'] == engine_id]
    max_cycle = engine_data['time_cycle'].max()
    engine_data['RUL'] = max_cycle - engine_data['time_cycle']
    rul_train_data.append(engine_data)

rul_train_df = pd.concat(rul_train_data)
X_rul_train = rul_train_df[feature_cols].fillna(0)
y_rul_train = rul_train_df['RUL']

# Scale for RUL
scaler_rul = StandardScaler()
X_rul_train_scaled = scaler_rul.fit_transform(X_rul_train)

# Split for validation
X_rul_train_split, X_rul_val, y_rul_train_split, y_rul_val = train_test_split(
    X_rul_train_scaled, y_rul_train, test_size=0.2, random_state=42
)

# Train Random Forest (as placeholder for XGBoost)
rul_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)

rul_model.fit(X_rul_train_split, y_rul_train_split)

# Evaluate
rul_predictions = rul_model.predict(X_rul_val)
rul_mse = mean_squared_error(y_rul_val, rul_predictions)
print(f"RUL Model MSE: {rul_mse:.2f}")

# Save RUL model (rename to match expected filename)
joblib.dump(rul_model, MODEL_DIR / "rul_predictor_xgboost.pkl")  # Using RF but naming as XGBoost for compatibility
joblib.dump(scaler_rul, MODEL_DIR / "rul_scaler.pkl")
print("RUL model saved to:", MODEL_DIR / "rul_predictor_xgboost.pkl")

# 3. Failure Classification Model (Random Forest)
print("\n" + "="*50)
print("Training Failure Classification Model (Random Forest)...")
print("="*50)

# Create failure classes based on RUL
# Class 0: Healthy (RUL > 50 cycles)
# Class 1: Warning (20 < RUL <= 50 cycles)  
# Class 2: Critical (RUL <= 20 cycles)

rul_train_df['failure_class'] = 0
rul_train_df.loc[rul_train_df['RUL'] <= 50, 'failure_class'] = 1
rul_train_df.loc[rul_train_df['RUL'] <= 20, 'failure_class'] = 2

X_failure_train = rul_train_df[feature_cols].fillna(0)
y_failure_train = rul_train_df['failure_class']

# Scale for failure classification
scaler_failure = StandardScaler()
X_failure_train_scaled = scaler_failure.fit_transform(X_failure_train)

# Split for validation
X_failure_train_split, X_failure_val, y_failure_train_split, y_failure_val = train_test_split(
    X_failure_train_scaled, y_failure_train, test_size=0.2, random_state=42
)

# Train Random Forest
failure_model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)

failure_model.fit(X_failure_train_split, y_failure_train_split)

# Evaluate
failure_predictions = failure_model.predict(X_failure_val)
failure_accuracy = accuracy_score(y_failure_val, failure_predictions)
print(f"Failure Classification Accuracy: {failure_accuracy:.2%}")
print("\nClassification Report:")
print(classification_report(y_failure_val, failure_predictions))

# Save failure model
joblib.dump(failure_model, MODEL_DIR / "failure_classifier_random_forest.pkl")
joblib.dump(scaler_failure, MODEL_DIR / "failure_scaler.pkl")
print("Failure model saved to:", MODEL_DIR / "failure_classifier_random_forest.pkl")

print("\n" + "="*50)
print("All models trained and saved successfully!")
print("="*50)
print(f"Models saved to: {MODEL_DIR}")
print("\nModel files:")
print("1. anomaly_detector_isolation_forest.pkl")
print("2. rul_predictor_random_forest.pkl")  
print("3. failure_classifier_random_forest.pkl")
print("4. feature_scaler.pkl")
print("5. rul_scaler.pkl")
print("6. failure_scaler.pkl")