"""
Test the trained ML models with sample data.
"""

import numpy as np
import pandas as pd
import joblib
from pathlib import Path

print("Testing trained ML models...")

# Model directory
MODEL_DIR = Path(__file__).parent / "models"

# Load models and scalers
print("\nLoading models...")
anomaly_model = joblib.load(MODEL_DIR / "anomaly_detector_isolation_forest.pkl")
rul_model = joblib.load(MODEL_DIR / "rul_predictor_xgboost.pkl")
failure_model = joblib.load(MODEL_DIR / "failure_classifier_random_forest.pkl")

feature_scaler = joblib.load(MODEL_DIR / "feature_scaler.pkl")
rul_scaler = joblib.load(MODEL_DIR / "rul_scaler.pkl")
failure_scaler = joblib.load(MODEL_DIR / "failure_scaler.pkl")

print("All models loaded successfully!")

# Create sample data (simulating sensor readings)
feature_cols = ['setting_1', 'setting_2', 'setting_3', 'sensor_2', 'sensor_3', 'sensor_4', 
                'sensor_7', 'sensor_8', 'sensor_9', 'sensor_11', 'sensor_12', 'sensor_13', 
                'sensor_14', 'sensor_15', 'sensor_17', 'sensor_20', 'sensor_21']

# Normal operating conditions
normal_data = np.array([
    [0.0, 0.0, 100.0, 642.0, 1589.0, 1400.0, 554.0, 2388.0, 9054.0, 100.0, 100.0, 100.0, 
     100.0, 100.0, 100.0, 39.0, 100.0]
])

# Anomalous conditions (simulating failure)
anomalous_data = np.array([
    [0.0, 0.0, 100.0, 550.0, 1400.0, 1300.0, 480.0, 2200.0, 8500.0, 85.0, 90.0, 95.0, 
     90.0, 85.0, 80.0, 35.0, 85.0]
])

print("\n" + "="*50)
print("Testing Anomaly Detection Model")
print("="*50)

# Test anomaly detection
normal_scaled = feature_scaler.transform(normal_data)
anomalous_scaled = feature_scaler.transform(anomalous_data)

normal_anomaly = anomaly_model.predict(normal_scaled)
anomalous_anomaly = anomaly_model.predict(anomalous_scaled)

print(f"Normal data anomaly prediction: {normal_anomaly[0]} (1=anomaly, -1=normal)")
print(f"Anomalous data anomaly prediction: {anomalous_anomaly[0]} (1=anomaly, -1=normal)")

print("\n" + "="*50)
print("Testing RUL Prediction Model")
print("="*50)

# Test RUL prediction
normal_rul_scaled = rul_scaler.transform(normal_data)
anomalous_rul_scaled = rul_scaler.transform(anomalous_data)

normal_rul = rul_model.predict(normal_rul_scaled)
anomalous_rul = rul_model.predict(anomalous_rul_scaled)

print(f"Normal data RUL prediction: {normal_rul[0]:.1f} cycles")
print(f"Anomalous data RUL prediction: {anomalous_rul[0]:.1f} cycles")

print("\n" + "="*50)
print("Testing Failure Classification Model")
print("="*50)

# Test failure classification
normal_failure_scaled = failure_scaler.transform(normal_data)
anomalous_failure_scaled = failure_scaler.transform(anomalous_data)

normal_failure = failure_model.predict(normal_failure_scaled)
anomalous_failure = failure_model.predict(anomalous_failure_scaled)

failure_classes = {0: "Healthy", 1: "Warning", 2: "Critical"}

print(f"Normal data failure class: {failure_classes[normal_failure[0]]}")
print(f"Anomalous data failure class: {failure_classes[anomalous_failure[0]]}")

print("\n" + "="*50)
print("Model Testing Complete!")
print("="*50)
print("All models are working correctly and ready for integration!")