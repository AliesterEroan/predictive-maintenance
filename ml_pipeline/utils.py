"""
ML utilities for the Industry 4.0 Predictive Maintenance System.
Helper functions for model operations and data handling.
"""

import sys
import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from datetime import datetime

from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class ModelUtils:
    """Utility functions for ML model operations."""
    
    def __init__(self, models_dir: str = "ml_pipeline/models"):
        """
        Initialize model utilities.
        
        Args:
            models_dir: Directory to store/load models
        """
        # Use resource_path for PyInstaller compatibility
        self.models_dir = Path(resource_path(models_dir))
        # For development, ensure directory exists (but not in frozen mode)
        if not getattr(sys, 'frozen', False):
            if not self.models_dir.exists():
                self.models_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Model utilities initialized with models directory: {self.models_dir}")
    
    def save_model(self, model: Any, model_name: str, metadata: Optional[Dict] = None) -> str:
        """
        Save a trained model to disk.
        
        Args:
            model: Trained model object
            model_name: Name for the model file
            metadata: Optional metadata dict to save with model
            
        Returns:
            Path to saved model
        """
        model_path = self.models_dir / f"{model_name}.pkl"
        
        # Save model
        joblib.dump(model, model_path)
        
        # Save metadata if provided
        if metadata:
            metadata_path = self.models_dir / f"{model_name}_metadata.pkl"
            joblib.dump(metadata, metadata_path)
        
        logger.info(f"Model saved: {model_path}")
        return str(model_path)
    
    def load_model(self, model_name: str) -> Tuple[Any, Optional[Dict]]:
        """
        Load a model from disk.
        
        Args:
            model_name: Name of the model file
            
        Returns:
            Tuple of (model object, metadata dict or None)
        """
        model_path = self.models_dir / f"{model_name}.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        model = joblib.load(model_path)
        
        # Load metadata if exists
        metadata = None
        metadata_path = self.models_dir / f"{model_name}_metadata.pkl"
        if metadata_path.exists():
            metadata = joblib.load(metadata_path)
        
        logger.info(f"Model loaded: {model_path}")
        return model, metadata
    
    def list_models(self) -> List[str]:
        """
        List all available models in the models directory.
        
        Returns:
            List of model names (without .pkl extension)
        """
        models = []
        for file in self.models_dir.glob("*.pkl"):
            if not file.name.endswith("_metadata.pkl"):
                models.append(file.stem)
        
        logger.info(f"Found {len(models)} models")
        return models
    
    def delete_model(self, model_name: str):
        """
        Delete a model and its metadata.
        
        Args:
            model_name: Name of the model to delete
        """
        model_path = self.models_dir / f"{model_name}.pkl"
        metadata_path = self.models_dir / f"{model_name}_metadata.pkl"
        
        if model_path.exists():
            model_path.unlink()
            logger.info(f"Deleted model: {model_path}")
        
        if metadata_path.exists():
            metadata_path.unlink()
            logger.info(f"Deleted metadata: {metadata_path}")
    
    def create_model_metadata(self, model_name: str, model_type: str, 
                            training_samples: int, features: List[str],
                            metrics: Dict[str, float], 
                            training_date: Optional[datetime] = None) -> Dict:
        """
        Create metadata dictionary for a model.
        
        Args:
            model_name: Name of the model
            model_type: Type of model (e.g., 'anomaly_detection', 'rul_prediction')
            training_samples: Number of samples used for training
            features: List of feature names used
            metrics: Dict of evaluation metrics
            training_date: Date when model was trained
            
        Returns:
            Metadata dictionary
        """
        metadata = {
            "model_name": model_name,
            "model_type": model_type,
            "training_samples": training_samples,
            "features": features,
            "metrics": metrics,
            "training_date": training_date or datetime.utcnow(),
            "version": "1.0"
        }
        
        return metadata


class DataUtils:
    """Utility functions for data handling."""
    
    @staticmethod
    def split_data_by_time(df: pd.DataFrame, timestamp_col: str = 'timestamp',
                          train_ratio: float = 0.7, val_ratio: float = 0.15) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data chronologically into train, validation, and test sets.
        
        Args:
            df: DataFrame with timestamp column
            timestamp_col: Name of timestamp column
            train_ratio: Ratio of training data
            val_ratio: Ratio of validation data
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        df = df.copy()
        df = df.sort_values(timestamp_col)
        
        n = len(df)
        train_end = int(n * train_ratio)
        val_end = int(n * (train_ratio + val_ratio))
        
        train_df = df.iloc[:train_end]
        val_df = df.iloc[train_end:val_end]
        test_df = df.iloc[val_end:]
        
        logger.info(f"Data split: train={len(train_df)}, val={len(val_df)}, test={len(test_df)}")
        return train_df, val_df, test_df
    
    @staticmethod
    def create_sequences(data: np.ndarray, sequence_length: int, 
                        prediction_horizon: int = 1) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for time series forecasting.
        
        Args:
            data: Input data array
            sequence_length: Length of input sequences
            prediction_horizon: Number of steps to predict
            
        Returns:
            Tuple of (X sequences, y targets)
        """
        X, y = [], []
        
        for i in range(len(data) - sequence_length - prediction_horizon + 1):
            X.append(data[i:i + sequence_length])
            y.append(data[i + sequence_length:i + sequence_length + prediction_horizon])
        
        X = np.array(X)
        y = np.array(y)
        
        logger.info(f"Created sequences: X shape={X.shape}, y shape={y.shape}")
        return X, y
    
    @staticmethod
    def balance_dataset(df: pd.DataFrame, target_col: str, 
                       method: str = 'undersample') -> pd.DataFrame:
        """
        Balance imbalanced dataset.
        
        Args:
            df: Input DataFrame
            target_col: Name of target column
            method: Balancing method ('undersample' or 'oversample')
            
        Returns:
            Balanced DataFrame
        """
        from collections import Counter
        
        class_counts = Counter(df[target_col])
        min_count = min(class_counts.values())
        
        if method == 'undersample':
            balanced_dfs = []
            for class_value in class_counts.keys():
                class_df = df[df[target_col] == class_value]
                balanced_dfs.append(class_df.sample(n=min_count, random_state=42))
            
            balanced_df = pd.concat(balanced_dfs)
        else:
            # Simple oversample
            balanced_dfs = []
            for class_value, count in class_counts.items():
                class_df = df[df[target_col] == class_value]
                if count < min_count:
                    # Oversample minority class
                    oversampled = class_df.sample(n=min_count, replace=True, random_state=42)
                    balanced_dfs.append(oversampled)
                else:
                    balanced_dfs.append(class_df)
            
            balanced_df = pd.concat(balanced_dfs)
        
        balanced_df = balanced_df.sample(frac=1, random_state=42).reset_index(drop=True)
        logger.info(f"Balanced dataset: {method}, original={len(df)}, balanced={len(balanced_df)}")
        
        return balanced_df
    
    @staticmethod
    def detect_outliers(df: pd.DataFrame, columns: List[str], 
                      method: str = 'iqr', threshold: float = 1.5) -> pd.DataFrame:
        """
        Detect outliers in specified columns.
        
        Args:
            df: Input DataFrame
            columns: List of columns to check for outliers
            method: Detection method ('iqr' or 'zscore')
            threshold: Threshold for outlier detection
            
        Returns:
            DataFrame with outlier flags
        """
        df = df.copy()
        
        for col in columns:
            if col not in df.columns:
                continue
            
            if method == 'iqr':
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                df[f'{col}_is_outlier'] = (df[col] < lower_bound) | (df[col] > upper_bound)
            
            elif method == 'zscore':
                mean = df[col].mean()
                std = df[col].std()
                z_scores = np.abs((df[col] - mean) / std)
                df[f'{col}_is_outlier'] = z_scores > threshold
        
        logger.info(f"Outlier detection completed using {method} method")
        return df
    
    @staticmethod
    def calculate_rul(df: pd.DataFrame, failure_col: str = 'is_failure',
                    timestamp_col: str = 'timestamp') -> pd.DataFrame:
        """
        Calculate Remaining Useful Life (RUL) for each sample.
        
        Args:
            df: DataFrame with failure indicators
            failure_col: Name of failure indicator column
            timestamp_col: Name of timestamp column
            
        Returns:
            DataFrame with RUL column added
        """
        df = df.copy()
        df = df.sort_values(timestamp_col)
        
        rul_values = []
        current_rul = 0
        
        # Iterate backwards to calculate RUL
        for idx in range(len(df) - 1, -1, -1):
            if df.iloc[idx][failure_col]:
                current_rul = 0
            else:
                current_rul += 1
            rul_values.append(current_rul)
        
        df['rul'] = rul_values[::-1]
        
        logger.info("RUL calculation completed")
        return df


class EvaluationUtils:
    """Utility functions for model evaluation."""
    
    @staticmethod
    def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray,
                         task_type: str = 'classification') -> Dict[str, float]:
        """
        Calculate evaluation metrics.
        
        Args:
            y_true: True values
            y_pred: Predicted values
            task_type: Type of task ('classification' or 'regression')
            
        Returns:
            Dict of metric names and values
        """
        from sklearn.metrics import (
            accuracy_score, precision_score, recall_score, f1_score,
            mean_squared_error, mean_absolute_error, r2_score,
            roc_auc_score, confusion_matrix
        )
        
        metrics = {}
        
        if task_type == 'classification':
            metrics['accuracy'] = accuracy_score(y_true, y_pred)
            metrics['precision'] = precision_score(y_true, y_pred, average='weighted', zero_division=0)
            metrics['recall'] = recall_score(y_true, y_pred, average='weighted', zero_division=0)
            metrics['f1'] = f1_score(y_true, y_pred, average='weighted', zero_division=0)
            
            try:
                metrics['roc_auc'] = roc_auc_score(y_true, y_pred)
            except:
                pass
        
        elif task_type == 'regression':
            metrics['mse'] = mean_squared_error(y_true, y_pred)
            metrics['rmse'] = np.sqrt(metrics['mse'])
            metrics['mae'] = mean_absolute_error(y_true, y_pred)
            metrics['r2'] = r2_score(y_true, y_pred)
        
        return metrics
    
    @staticmethod
    def print_classification_report(y_true: np.ndarray, y_pred: np.ndarray):
        """Print detailed classification report."""
        from sklearn.metrics import classification_report
        print(classification_report(y_true, y_pred))
    
    @staticmethod
    def plot_feature_importance(feature_names: List[str], importances: np.ndarray,
                               top_n: int = 20, title: str = "Feature Importance"):
        """
        Plot feature importance.
        
        Args:
            feature_names: List of feature names
            importances: Array of importance values
            top_n: Number of top features to show
            title: Plot title
        """
        import matplotlib.pyplot as plt
        
        # Sort features by importance
        indices = np.argsort(importances)[::-1][:top_n]
        
        plt.figure(figsize=(10, 6))
        plt.title(title)
        plt.bar(range(len(indices)), importances[indices])
        plt.xticks(range(len(indices)), [feature_names[i] for i in indices], rotation=45, ha='right')
        plt.tight_layout()
        plt.show()
