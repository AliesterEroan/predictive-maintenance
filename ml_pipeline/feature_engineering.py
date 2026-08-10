"""
Feature engineering for the Industry 4.0 Predictive Maintenance System.
Handles data preprocessing and feature creation for ML models.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA

from shared.logger import get_logger

logger = get_logger(__name__)


class FeatureEngineer:
    """Handles feature engineering for predictive maintenance models."""
    
    def __init__(self):
        """Initialize feature engineer."""
        self.scalers: Dict[str, StandardScaler] = {}
        logger.info("Feature engineer initialized")
    
    def create_time_features(self, df: pd.DataFrame, timestamp_col: str = 'timestamp') -> pd.DataFrame:
        """
        Create time-based features from timestamp.
        
        Args:
            df: DataFrame with timestamp column
            timestamp_col: Name of timestamp column
            
        Returns:
            DataFrame with added time features
        """
        df = df.copy()
        df[timestamp_col] = pd.to_datetime(df[timestamp_col])
        
        df['hour'] = df[timestamp_col].dt.hour
        df['day_of_week'] = df[timestamp_col].dt.dayofweek
        df['day_of_month'] = df[timestamp_col].dt.day
        df['month'] = df[timestamp_col].dt.month
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        logger.info("Created time features")
        return df
    
    def create_rolling_features(self, df: pd.DataFrame, value_cols: List[str], 
                                windows: List[int] = [5, 10, 20]) -> pd.DataFrame:
        """
        Create rolling window features (mean, std, min, max).
        
        Args:
            df: DataFrame with sensor data
            value_cols: List of columns to create rolling features for
            windows: List of window sizes
            
        Returns:
            DataFrame with added rolling features
        """
        df = df.copy()
        df = df.sort_values('timestamp')
        
        for col in value_cols:
            if col not in df.columns:
                continue
            
            for window in windows:
                df[f'{col}_rolling_mean_{window}'] = df[col].rolling(window=window, min_periods=1).mean()
                df[f'{col}_rolling_std_{window}'] = df[col].rolling(window=window, min_periods=1).std()
                df[f'{col}_rolling_min_{window}'] = df[col].rolling(window=window, min_periods=1).min()
                df[f'{col}_rolling_max_{window}'] = df[col].rolling(window=window, min_periods=1).max()
        
        # Fill NaN values created by rolling windows
        df = df.bfill().ffill()
        
        logger.info(f"Created rolling features for {len(value_cols)} columns")
        return df
    
    def create_lag_features(self, df: pd.DataFrame, value_cols: List[str], 
                          lags: List[int] = [1, 2, 3, 5]) -> pd.DataFrame:
        """
        Create lag features for time series data.
        
        Args:
            df: DataFrame with sensor data
            value_cols: List of columns to create lag features for
            lags: List of lag periods
            
        Returns:
            DataFrame with added lag features
        """
        df = df.copy()
        df = df.sort_values('timestamp')
        
        for col in value_cols:
            if col not in df.columns:
                continue
            
            for lag in lags:
                df[f'{col}_lag_{lag}'] = df[col].shift(lag)
        
        # Fill NaN values created by lagging
        df = df.bfill().ffill()
        
        logger.info(f"Created lag features for {len(value_cols)} columns")
        return df
    
    def create_statistical_features(self, df: pd.DataFrame, value_cols: List[str]) -> pd.DataFrame:
        """
        Create statistical features across sensor readings.
        
        Args:
            df: DataFrame with sensor data
            value_cols: List of columns to create statistical features for
            
        Returns:
            DataFrame with added statistical features
        """
        df = df.copy()
        
        if len(value_cols) >= 2:
            # Correlation between sensors
            if 'vibration_hz' in value_cols and 'temperature_c' in value_cols:
                df['vib_temp_ratio'] = df['vibration_hz'] / (df['temperature_c'] + 1)
            
            if 'vibration_hz' in value_cols and 'pressure_bar' in value_cols:
                df['vib_pressure_ratio'] = df['vibration_hz'] / (df['pressure_bar'] + 1)
            
            if 'temperature_c' in value_cols and 'pressure_bar' in value_cols:
                df['temp_pressure_ratio'] = df['temperature_c'] / (df['pressure_bar'] + 1)
        
        # Rate of change features
        for col in value_cols:
            if col in df.columns:
                df[f'{col}_rate_of_change'] = df[col].diff().fillna(0)
        
        logger.info("Created statistical features")
        return df
    
    def create_anomaly_features(self, df: pd.DataFrame, thresholds: Dict[str, float]) -> pd.DataFrame:
        """
        Create anomaly-related features based on thresholds.
        
        Args:
            df: DataFrame with sensor data
            thresholds: Dict of sensor thresholds
            
        Returns:
            DataFrame with added anomaly features
        """
        df = df.copy()
        
        for sensor, threshold in thresholds.items():
            if sensor in df.columns:
                df[f'{sensor}_pct_of_threshold'] = df[sensor] / threshold
                df[f'{sensor}_above_threshold'] = (df[sensor] > threshold).astype(int)
        
        # Overall anomaly score
        threshold_cols = [col for col in df.columns if 'pct_of_threshold' in col]
        if threshold_cols:
            df['overall_threshold_score'] = df[threshold_cols].mean(axis=1)
        
        logger.info("Created anomaly features")
        return df
    
    def scale_features(self, df: pd.DataFrame, feature_cols: List[str], 
                      method: str = 'standard', fit: bool = True) -> Tuple[pd.DataFrame, Dict]:
        """
        Scale features using specified method.
        
        Args:
            df: DataFrame with features
            feature_cols: List of columns to scale
            method: Scaling method ('standard' or 'minmax')
            fit: Whether to fit the scaler (True for training, False for inference)
            
        Returns:
            Tuple of (scaled DataFrame, scaler dict)
        """
        df = df.copy()
        scaler_dict = {}
        
        for col in feature_cols:
            if col not in df.columns:
                continue
            
            scaler_key = f"{col}_{method}"
            
            if method == 'standard':
                if fit or scaler_key not in self.scalers:
                    scaler = StandardScaler()
                    df[col] = scaler.fit_transform(df[[col]])
                    self.scalers[scaler_key] = scaler
                else:
                    scaler = self.scalers[scaler_key]
                    df[col] = scaler.transform(df[[col]])
            elif method == 'minmax':
                if fit or scaler_key not in self.scalers:
                    scaler = MinMaxScaler()
                    df[col] = scaler.fit_transform(df[[col]])
                    self.scalers[scaler_key] = scaler
                else:
                    scaler = self.scalers[scaler_key]
                    df[col] = scaler.transform(df[[col]])
            
            scaler_dict[col] = self.scalers[scaler_key]
        
        logger.info(f"Scaled {len(feature_cols)} features using {method} scaling")
        return df, scaler_dict
    
    def apply_pca(self, df: pd.DataFrame, feature_cols: List[str], 
                 n_components: Optional[int] = None, variance_threshold: float = 0.95,
                 fit: bool = True) -> Tuple[pd.DataFrame, Optional[PCA]]:
        """
        Apply PCA for dimensionality reduction.
        
        Args:
            df: DataFrame with features
            feature_cols: List of columns to apply PCA to
            n_components: Number of components (None for auto based on variance)
            variance_threshold: Minimum variance to retain (if n_components is None)
            fit: Whether to fit PCA (True for training, False for inference)
            
        Returns:
            Tuple of (DataFrame with PCA components, PCA object)
        """
        df = df.copy()
        
        if not hasattr(self, 'pca') or fit:
            self.pca = PCA(n_components=n_components)
            
            components = self.pca.fit_transform(df[feature_cols])
            
            # Determine number of components based on variance
            if n_components is None:
                n_components = np.argmax(np.cumsum(self.pca.explained_variance_ratio_) >= variance_threshold) + 1
                logger.info(f"PCA: Selected {n_components} components for {variance_threshold*100:.1f}% variance")
        else:
            components = self.pca.transform(df[feature_cols])
        
        # Add PCA components to DataFrame
        for i in range(components.shape[1]):
            df[f'pca_component_{i}'] = components[:, i]
        
        logger.info(f"Applied PCA: {components.shape[1]} components")
        return df, self.pca
    
    def prepare_features(self, df: pd.DataFrame, config: Dict) -> pd.DataFrame:
        """
        Apply complete feature engineering pipeline.
        
        Args:
            df: Raw sensor data DataFrame
            config: Configuration dict for feature engineering
            
        Returns:
            DataFrame with engineered features
        """
        df = df.copy()
        
        # Time features
        if config.get('create_time_features', True):
            df = self.create_time_features(df, config.get('timestamp_col', 'timestamp'))
        
        # Rolling features
        if config.get('create_rolling_features', True):
            df = self.create_rolling_features(
                df, 
                config.get('sensor_columns', ['vibration_hz', 'temperature_c', 'pressure_bar']),
                config.get('rolling_windows', [5, 10, 20])
            )
        
        # Lag features
        if config.get('create_lag_features', True):
            df = self.create_lag_features(
                df,
                config.get('sensor_columns', ['vibration_hz', 'temperature_c', 'pressure_bar']),
                config.get('lag_periods', [1, 2, 3, 5])
            )
        
        # Statistical features
        if config.get('create_statistical_features', True):
            df = self.create_statistical_features(
                df,
                config.get('sensor_columns', ['vibration_hz', 'temperature_c', 'pressure_bar'])
            )
        
        # Anomaly features
        if config.get('create_anomaly_features', True):
            df = self.create_anomaly_features(
                df,
                config.get('anomaly_thresholds', {})
            )
        
        # Scale features
        if config.get('scale_features', True):
            feature_cols = config.get('feature_columns_to_scale', [])
            if feature_cols:
                df, _ = self.scale_features(
                    df,
                    feature_cols,
                    config.get('scaling_method', 'standard'),
                    config.get('fit_scalers', True)
                )
        
        # PCA
        if config.get('apply_pca', False):
            pca_cols = config.get('pca_columns', [])
            if pca_cols:
                df, _ = self.apply_pca(
                    df,
                    pca_cols,
                    config.get('pca_n_components'),
                    config.get('pca_variance_threshold', 0.95),
                    config.get('fit_pca', True)
                )
        
        logger.info("Feature engineering pipeline completed")
        return df
    
    def get_feature_importance(self, feature_names: List[str], importances: np.ndarray) -> Dict[str, float]:
        """
        Create a dictionary of feature importances.
        
        Args:
            feature_names: List of feature names
            importances: Array of importance values
            
        Returns:
            Dict mapping feature names to importance values
        """
        return dict(zip(feature_names, importances))
