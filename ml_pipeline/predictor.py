"""
ML predictor for the Industry 4.0 Predictive Maintenance System.
Handles batch and real-time inference for anomaly detection and RUL prediction.
"""

import sys
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime

from ml_pipeline.feature_engineering import FeatureEngineer
from ml_pipeline.utils import ModelUtils
from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class MLPredictor:
    """Handles ML model inference for anomaly detection and RUL prediction."""
    
    def __init__(self, models_dir: str = "ml_pipeline/models"):
        """
        Initialize ML predictor.
        
        Args:
            models_dir: Directory containing trained models
        """
        self.feature_engineer = FeatureEngineer()
        # Use resource_path for PyInstaller compatibility
        self.model_utils = ModelUtils(resource_path(models_dir))
        
        self.anomaly_model: Optional[Any] = None
        self.rul_model: Optional[Any] = None
        self.failure_model: Optional[Any] = None
        
        self.anomaly_metadata: Optional[Dict] = None
        self.rul_metadata: Optional[Dict] = None
        self.failure_metadata: Optional[Dict] = None
        
        logger.info("ML predictor initialized")
    
    def load_anomaly_model(self, model_name: str = "anomaly_detector_isolation_forest"):
        """
        Load anomaly detection model.
        
        Args:
            model_name: Name of the model file
        """
        try:
            self.anomaly_model, self.anomaly_metadata = self.model_utils.load_model(model_name)
            logger.info(f"Anomaly model loaded: {model_name}")
        except FileNotFoundError as e:
            logger.warning(f"Anomaly model not found: {e}")
    
    def load_rul_model(self, model_name: str = "rul_predictor_xgboost"):
        """
        Load RUL prediction model.
        
        Args:
            model_name: Name of the model file
        """
        try:
            self.rul_model, self.rul_metadata = self.model_utils.load_model(model_name)
            logger.info(f"RUL model loaded: {model_name}")
        except FileNotFoundError as e:
            logger.warning(f"RUL model not found: {e}")
    
    def load_failure_model(self, model_name: str = "failure_classifier_random_forest"):
        """
        Load failure classification model.
        
        Args:
            model_name: Name of the model file
        """
        try:
            self.failure_model, self.failure_metadata = self.model_utils.load_model(model_name)
            logger.info(f"Failure model loaded: {model_name}")
        except FileNotFoundError as e:
            logger.warning(f"Failure model not found: {e}")
    
    def load_all_models(self):
        """Load all available models."""
        self.load_anomaly_model()
        self.load_rul_model()
        self.load_failure_model()
    
    def predict_anomaly(self, data: pd.DataFrame, sensor_columns: List[str]) -> pd.DataFrame:
        """
        Predict anomalies for given sensor data.
        
        Args:
            data: Sensor data DataFrame
            sensor_columns: List of sensor column names
            
        Returns:
            DataFrame with anomaly predictions
        """
        if self.anomaly_model is None:
            # Fallback: Use threshold-based detection
            logger.warning("Anomaly model not loaded, using threshold-based fallback")
            return self._threshold_based_anomaly_detection(data, sensor_columns)
        
        logger.info("Running anomaly detection")
        
        # Prepare features using same config as training
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': False,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False,
            'fit_scalers': False  # Use fitted scalers from training
        }
        
        df_features = self.feature_engineer.prepare_features(data, feature_config)
        
        # Select feature columns
        if self.anomaly_metadata and 'features' in self.anomaly_metadata:
            feature_cols = self.anomaly_metadata['features']
        else:
            feature_cols = [col for col in df_features.columns 
                           if col not in ['machine_id', 'timestamp', 'data_source'] 
                           and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        
        # Predict
        predictions = self.anomaly_model.predict(X)
        anomaly_scores = self.anomaly_model.decision_function(X) if hasattr(self.anomaly_model, 'decision_function') else predictions
        
        # Add predictions to original data
        data = data.copy()
        data['anomaly_prediction'] = predictions
        data['anomaly_score'] = (anomaly_scores - anomaly_scores.min()) / (anomaly_scores.max() - anomaly_scores.min() + 1e-8)
        data['is_anomaly'] = (predictions == -1).astype(int)
        
        logger.info(f"Anomaly detection completed: {data['is_anomaly'].sum()} anomalies detected")
        return data
    
    def _threshold_based_anomaly_detection(self, data: pd.DataFrame, sensor_columns: List[str]) -> pd.DataFrame:
        """
        Fallback threshold-based anomaly detection.
        
        Args:
            data: DataFrame with sensor readings
            sensor_columns: List of sensor column names
            
        Returns:
            DataFrame with anomaly predictions
        """
        from shared.constants import ANOMALY_THRESHOLDS
        
        data = data.copy()
        
        # Calculate anomaly score based on threshold proximity
        anomaly_scores = []
        for _, row in data.iterrows():
            score = 0
            for sensor in sensor_columns:
                if sensor in row and sensor in ANOMALY_THRESHOLDS:
                    threshold = ANOMALY_THRESHOLDS[sensor]
                    score += min(1.0, row[sensor] / threshold)
            
            anomaly_scores.append(score / len(sensor_columns) if sensor_columns else 0)
        
        data['anomaly_score'] = anomaly_scores
        data['is_anomaly'] = (data['anomaly_score'] > 0.7).astype(int)
        data['anomaly_prediction'] = data['is_anomaly'].replace({0: 1, 1: -1})
        
        return data
    
    def predict_rul(self, data: pd.DataFrame, sensor_columns: List[str]) -> pd.DataFrame:
        """
        Predict Remaining Useful Life for given sensor data.
        
        Args:
            data: DataFrame with sensor readings
            sensor_columns: List of sensor column names
            
        Returns:
            DataFrame with RUL predictions added
        """
        if self.rul_model is None:
            logger.warning("RUL model not loaded, using synthetic RUL")
            data = data.copy()
            if 'anomaly_score' in data.columns:
                data['predicted_rul'] = (1 - data['anomaly_score']) * 100
            else:
                data['predicted_rul'] = 50  # Default value
            return data
        
        logger.info("Running RUL prediction")
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': True,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False,
            'fit_scalers': False
        }
        
        df_features = self.feature_engineer.prepare_features(data, feature_config)
        
        # Select feature columns
        if self.rul_metadata and 'features' in self.rul_metadata:
            feature_cols = self.rul_metadata['features']
        else:
            feature_cols = [col for col in df_features.columns 
                           if col not in ['machine_id', 'timestamp', 'data_source', 'rul'] 
                           and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        
        # Predict
        rul_predictions = self.rul_model.predict(X)
        
        # Add predictions to original data
        data = data.copy()
        data['predicted_rul'] = np.maximum(0, rul_predictions)  # Ensure non-negative
        
        logger.info(f"RUL prediction completed: avg RUL = {data['predicted_rul'].mean():.2f} hours")
        return data
    
    def predict_failure(self, data: pd.DataFrame, sensor_columns: List[str]) -> pd.DataFrame:
        """
        Predict failure probability for given sensor data.
        
        Args:
            data: DataFrame with sensor readings
            sensor_columns: List of sensor column names
            
        Returns:
            DataFrame with failure predictions added
        """
        if self.failure_model is None:
            logger.warning("Failure model not loaded, using anomaly-based prediction")
            data = data.copy()
            if 'anomaly_score' in data.columns:
                data['failure_probability'] = data['anomaly_score']
                data['predicted_failure'] = (data['anomaly_score'] > 0.7).astype(int)
            else:
                data['failure_probability'] = 0.1
                data['predicted_failure'] = 0
            return data
        
        logger.info("Running failure prediction")
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': True,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False,
            'fit_scalers': False
        }
        
        df_features = self.feature_engineer.prepare_features(data, feature_config)
        
        # Select feature columns
        if self.failure_metadata and 'features' in self.failure_metadata:
            feature_cols = self.failure_metadata['features']
        else:
            feature_cols = [col for col in df_features.columns 
                           if col not in ['machine_id', 'timestamp', 'data_source', 'is_failure'] 
                           and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        
        # Predict
        failure_predictions = self.failure_model.predict(X)
        failure_probabilities = self.failure_model.predict_proba(X)[:, 1] if hasattr(self.failure_model, 'predict_proba') else failure_predictions
        
        # Add predictions to original data
        data = data.copy()
        data['predicted_failure'] = failure_predictions
        data['failure_probability'] = failure_probabilities
        
        logger.info(f"Failure prediction completed: {data['predicted_failure'].sum()} failures predicted")
        return data
    
    def predict_batch(self, data: pd.DataFrame, sensor_columns: List[str],
                     predictions: List[str] = None) -> pd.DataFrame:
        """
        Run multiple predictions on batch data.
        
        Args:
            data: DataFrame with sensor readings
            sensor_columns: List of sensor column names
            predictions: List of prediction types ('anomaly', 'rul', 'failure')
            
        Returns:
            DataFrame with all requested predictions
        """
        if predictions is None:
            predictions = ['anomaly', 'rul', 'failure']
        
        result = data.copy()
        
        if 'anomaly' in predictions:
            result = self.predict_anomaly(result, sensor_columns)
        
        if 'rul' in predictions:
            result = self.predict_rul(result, sensor_columns)
        
        if 'failure' in predictions:
            result = self.predict_failure(result, sensor_columns)
        
        logger.info(f"Batch prediction completed: {len(predictions)} prediction types")
        return result
    
    def predict_realtime(self, reading: Dict, sensor_columns: List[str]) -> Dict:
        """
        Run predictions on a single real-time reading.
        
        Args:
            reading: Single sensor reading dict
            sensor_columns: List of sensor column names
            
        Returns:
            Dict with predictions
        """
        # Convert to DataFrame
        df = pd.DataFrame([reading])
        
        # Run predictions
        result = self.predict_batch(df, sensor_columns)
        
        # Return as dict
        return result.iloc[0].to_dict()
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about loaded models.
        
        Returns:
            Dict with model information
        """
        return {
            'anomaly_model': {
                'loaded': self.anomaly_model is not None,
                'metadata': self.anomaly_metadata
            },
            'rul_model': {
                'loaded': self.rul_model is not None,
                'metadata': self.rul_metadata
            },
            'failure_model': {
                'loaded': self.failure_model is not None,
                'metadata': self.failure_metadata
            }
        }
    
    def _threshold_based_anomaly_detection(self, data: pd.DataFrame, sensor_columns: List[str]) -> pd.DataFrame:
        """
        Fallback threshold-based anomaly detection when ML models are not available.
        
        Args:
            data: Sensor data DataFrame
            sensor_columns: List of sensor column names
            
        Returns:
            DataFrame with anomaly predictions
        """
        from shared.constants import ANOMALY_THRESHOLDS
        
        result = data.copy()
        
        # Calculate anomaly scores based on thresholds
        for col in sensor_columns:
            if col in result.columns:
                threshold = ANOMALY_THRESHOLDS.get(col, 1000)
                # Simple ratio-based score
                result[f'{col}_score'] = (result[col] / threshold).clip(0, 1)
        
        # Calculate overall anomaly score
        score_cols = [f'{col}_score' for col in sensor_columns if f'{col}_score' in result.columns]
        if score_cols:
            result['anomaly_score'] = result[score_cols].mean(axis=1)
        else:
            result['anomaly_score'] = 0.0
        
        # Determine if anomaly
        result['is_anomaly'] = result['anomaly_score'] > 0.7
        
        logger.info("Threshold-based anomaly detection completed")
        return result
