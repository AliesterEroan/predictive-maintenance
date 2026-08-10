"""
Model trainer for the Industry 4.0 Predictive Maintenance System.
Handles ML model training for anomaly detection and RUL prediction.
"""

import sys
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from pathlib import Path

from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import classification_report, mean_squared_error, r2_score
import xgboost as xgb

from ml_pipeline.feature_engineering import FeatureEngineer
from ml_pipeline.utils import ModelUtils, DataUtils, EvaluationUtils
from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class ModelTrainer:
    """Trains ML models for anomaly detection and RUL prediction."""
    
    def __init__(self, models_dir: str = "ml_pipeline/models"):
        """
        Initialize model trainer.
        
        Args:
            models_dir: Directory to save trained models
        """
        self.feature_engineer = FeatureEngineer()
        # Use resource_path for PyInstaller compatibility
        self.model_utils = ModelUtils(resource_path(models_dir))
        self.data_utils = DataUtils()
        self.eval_utils = EvaluationUtils()
        
        logger.info("Model trainer initialized")
    
    def train_anomaly_detector(self, df: pd.DataFrame, sensor_columns: List[str],
                              model_type: str = 'isolation_forest',
                              contamination: float = 0.05,
                              save_model: bool = True) -> Tuple[Any, Dict]:
        """
        Train an anomaly detection model.
        
        Args:
            df: Training data DataFrame
            sensor_columns: List of sensor column names
            model_type: Type of model ('isolation_forest' or 'one_class_svm')
            contamination: Expected proportion of outliers
            save_model: Whether to save the trained model
            
        Returns:
            Tuple of (trained model, training metrics)
        """
        logger.info(f"Training anomaly detector: {model_type}")
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': False,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False
        }
        
        df_features = self.feature_engineer.prepare_features(df, feature_config)
        
        # Select feature columns (exclude non-numeric columns)
        feature_cols = [col for col in df_features.columns 
                       if col not in ['machine_id', 'timestamp', 'data_source'] 
                       and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        
        # Train model
        if model_type == 'isolation_forest':
            model = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_estimators=100
            )
        else:
            from sklearn.svm import OneClassSVM
            model = OneClassSVM(nu=contamination, kernel='rbf')
        
        model.fit(X)
        
        # Calculate metrics
        predictions = model.predict(X)
        anomaly_count = (predictions == -1).sum()
        anomaly_rate = anomaly_count / len(predictions)
        
        metrics = {
            'anomaly_count': int(anomaly_count),
            'anomaly_rate': float(anomaly_rate),
            'training_samples': len(X),
            'feature_count': len(feature_cols),
            'contamination': contamination
        }
        
        # Save model
        if save_model:
            metadata = self.model_utils.create_model_metadata(
                model_name=f"anomaly_detector_{model_type}",
                model_type="anomaly_detection",
                training_samples=len(X),
                features=feature_cols,
                metrics=metrics
            )
            self.model_utils.save_model(model, f"anomaly_detector_{model_type}", metadata)
        
        logger.info(f"Anomaly detector trained: {metrics}")
        return model, metrics
    
    def train_rul_predictor(self, df: pd.DataFrame, sensor_columns: List[str],
                          model_type: str = 'xgboost',
                          test_size: float = 0.2,
                          save_model: bool = True) -> Tuple[Any, Dict]:
        """
        Train a Remaining Useful Life (RUL) prediction model.
        
        Args:
            df: Training data DataFrame with RUL labels
            sensor_columns: List of sensor column names
            model_type: Type of model ('xgboost', 'random_forest', or 'linear')
            test_size: Proportion of data for testing
            save_model: Whether to save the trained model
            
        Returns:
            Tuple of (trained model, training metrics)
        """
        logger.info(f"Training RUL predictor: {model_type}")
        
        # Ensure RUL column exists
        if 'rul' not in df.columns:
            # Create synthetic RUL based on anomaly scores
            df = df.copy()
            if 'anomaly_score' in df.columns:
                df['rul'] = (1 - df['anomaly_score']) * 100  # Simple synthetic RUL
            else:
                logger.warning("No RUL or anomaly_score column found, using random RUL")
                df['rul'] = np.random.uniform(10, 100, len(df))
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': True,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False
        }
        
        df_features = self.feature_engineer.prepare_features(df, feature_config)
        
        # Select feature columns
        feature_cols = [col for col in df_features.columns 
                       if col not in ['machine_id', 'timestamp', 'data_source', 'rul'] 
                       and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        y = df_features['rul']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Train model
        if model_type == 'xgboost':
            model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            )
        elif model_type == 'random_forest':
            model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        else:
            from sklearn.linear_model import LinearRegression
            model = LinearRegression()
        
        model.fit(X_train, y_train)
        
        # Calculate metrics
        y_pred = model.predict(X_test)
        metrics = {
            'mse': float(mean_squared_error(y_test, y_pred)),
            'rmse': float(np.sqrt(mean_squared_error(y_test, y_pred))),
            'mae': float(np.mean(np.abs(y_test - y_pred))),
            'r2': float(r2_score(y_test, y_pred)),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'feature_count': len(feature_cols)
        }
        
        # Save model
        if save_model:
            metadata = self.model_utils.create_model_metadata(
                model_name=f"rul_predictor_{model_type}",
                model_type="rul_prediction",
                training_samples=len(X_train),
                features=feature_cols,
                metrics=metrics
            )
            self.model_utils.save_model(model, f"rul_predictor_{model_type}", metadata)
        
        logger.info(f"RUL predictor trained: {metrics}")
        return model, metrics
    
    def train_failure_classifier(self, df: pd.DataFrame, sensor_columns: List[str],
                                model_type: str = 'random_forest',
                                test_size: float = 0.2,
                                save_model: bool = True) -> Tuple[Any, Dict]:
        """
        Train a failure classification model.
        
        Args:
            df: Training data DataFrame with failure labels
            sensor_columns: List of sensor column names
            model_type: Type of model ('random_forest', 'xgboost', or 'logistic')
            test_size: Proportion of data for testing
            save_model: Whether to save the trained model
            
        Returns:
            Tuple of (trained model, training metrics)
        """
        logger.info(f"Training failure classifier: {model_type}")
        
        # Ensure failure label exists
        if 'is_failure' not in df.columns:
            # Create synthetic failure labels based on anomaly scores
            df = df.copy()
            if 'anomaly_score' in df.columns:
                df['is_failure'] = (df['anomaly_score'] > 0.7).astype(int)
            else:
                logger.warning("No failure label found, using random labels")
                df['is_failure'] = np.random.choice([0, 1], len(df), p=[0.9, 0.1])
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_lag_features': True,
            'create_statistical_features': True,
            'create_anomaly_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns,
            'apply_pca': False
        }
        
        df_features = self.feature_engineer.prepare_features(df, feature_config)
        
        # Select feature columns
        feature_cols = [col for col in df_features.columns 
                       if col not in ['machine_id', 'timestamp', 'data_source', 'is_failure'] 
                       and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        y = df_features['is_failure']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Train model
        if model_type == 'random_forest':
            model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                class_weight='balanced'
            )
        elif model_type == 'xgboost':
            model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                scale_pos_weight=10
            )
        else:
            from sklearn.linear_model import LogisticRegression
            model = LogisticRegression(random_state=42, class_weight='balanced')
        
        model.fit(X_train, y_train)
        
        # Calculate metrics
        y_pred = model.predict(X_test)
        metrics = self.eval_utils.calculate_metrics(y_test, y_pred, task_type='classification')
        metrics['training_samples'] = len(X_train)
        metrics['test_samples'] = len(X_test)
        metrics['feature_count'] = len(feature_cols)
        
        # Save model
        if save_model:
            metadata = self.model_utils.create_model_metadata(
                model_name=f"failure_classifier_{model_type}",
                model_type="failure_classification",
                training_samples=len(X_train),
                features=feature_cols,
                metrics=metrics
            )
            self.model_utils.save_model(model, f"failure_classifier_{model_type}", metadata)
        
        logger.info(f"Failure classifier trained: {metrics}")
        return model, metrics
    
    def hyperparameter_tune(self, df: pd.DataFrame, sensor_columns: List[str],
                          model_type: str = 'random_forest',
                          task_type: str = 'classification') -> Tuple[Any, Dict]:
        """
        Perform hyperparameter tuning using GridSearchCV.
        
        Args:
            df: Training data DataFrame
            sensor_columns: List of sensor column names
            model_type: Type of model to tune
            task_type: Type of task ('classification' or 'regression')
            
        Returns:
            Tuple of (best model, best parameters)
        """
        logger.info(f"Hyperparameter tuning: {model_type}")
        
        # Prepare features
        feature_config = {
            'create_time_features': True,
            'create_rolling_features': True,
            'create_statistical_features': True,
            'scale_features': True,
            'feature_columns_to_scale': sensor_columns
        }
        
        df_features = self.feature_engineer.prepare_features(df, feature_config)
        
        feature_cols = [col for col in df_features.columns 
                       if col not in ['machine_id', 'timestamp', 'data_source'] 
                       and df_features[col].dtype in ['float64', 'int64']]
        
        X = df_features[feature_cols].fillna(0)
        
        # Determine target column
        if task_type == 'classification':
            y = df_features.get('is_failure', df_features.get('is_anomaly', 0))
        else:
            y = df_features.get('rul', df_features.get('anomaly_score', 0))
        
        # Define parameter grids
        if model_type == 'random_forest':
            if task_type == 'classification':
                model = RandomForestClassifier(random_state=42, class_weight='balanced')
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [5, 10, 15],
                    'min_samples_split': [2, 5, 10]
                }
            else:
                model = RandomForestRegressor(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [5, 10, 15],
                    'min_samples_split': [2, 5, 10]
                }
        elif model_type == 'xgboost':
            if task_type == 'classification':
                model = xgb.XGBClassifier(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [3, 6, 9],
                    'learning_rate': [0.01, 0.1, 0.2]
                }
            else:
                model = xgb.XGBRegressor(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [3, 6, 9],
                    'learning_rate': [0.01, 0.1, 0.2]
                }
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
        
        # Perform grid search
        grid_search = GridSearchCV(
            model, param_grid, cv=3, scoring='f1' if task_type == 'classification' else 'neg_mean_squared_error',
            n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X, y)
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        return grid_search.best_estimator_, grid_search.best_params_
