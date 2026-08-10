"""
Batch file parser for the Industry 4.0 Predictive Maintenance System.
Parses CSV, Excel, and JSON files with strict schema validation.
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from shared.constants import ALLOWED_FILE_EXTENSIONS, DATA_SOURCES
from shared.validators import DataValidator, ValidationError
from shared.logger import get_logger

logger = get_logger(__name__)


class BatchParserError(Exception):
    """Custom exception for batch parsing errors."""
    pass


class BatchParser:
    """Parses batch files (CSV, Excel, JSON) for sensor data ingestion."""
    
    def __init__(self):
        """Initialize batch parser."""
        self.required_columns = ["machine_id", "timestamp"]
        self.optional_columns = ["vibration_hz", "temperature_c", "pressure_bar"]
        logger.info("Batch parser initialized")
    
    def parse_file(self, file_path: str) -> Tuple[pd.DataFrame, str]:
        """
        Parse a batch file and return DataFrame with data source type.
        
        Args:
            file_path: Path to the file to parse
            
        Returns:
            Tuple of (DataFrame, data_source_type)
            
        Raises:
            BatchParserError: If parsing fails
        """
        path = Path(file_path)
        
        # Validate file extension
        try:
            DataValidator.validate_file_extension(str(path))
        except ValidationError as e:
            raise BatchParserError(f"Invalid file: {e}")
        
        # Determine data source type
        ext = path.suffix.lower()
        data_source = ext.replace(".", "").upper()
        if data_source == "XLSX":
            data_source = "EXCEL"
        
        logger.info(f"Parsing file: {file_path} (type: {data_source})")
        
        # Parse based on file type
        try:
            if ext == ".csv":
                df = self._parse_csv(path)
            elif ext in [".xlsx", ".xls"]:
                df = self._parse_excel(path)
            elif ext == ".json":
                df = self._parse_json(path)
            else:
                raise BatchParserError(f"Unsupported file type: {ext}")
            
            # Validate DataFrame structure
            self._validate_dataframe(df)
            
            logger.info(f"Successfully parsed {len(df)} records from {file_path}")
            return df, data_source
            
        except Exception as e:
            logger.error(f"Failed to parse file {file_path}: {e}")
            raise BatchParserError(f"Parsing failed: {e}")
    
    def _parse_csv(self, path: Path) -> pd.DataFrame:
        """Parse CSV file."""
        try:
            df = pd.read_csv(path, encoding='utf-8')
            return df
        except UnicodeDecodeError:
            # Try with different encoding
            df = pd.read_csv(path, encoding='latin-1')
            return df
    
    def _parse_excel(self, path: Path) -> pd.DataFrame:
        """Parse Excel file."""
        df = pd.read_excel(path, engine='openpyxl')
        return df
    
    def _parse_json(self, path: Path) -> pd.DataFrame:
        """Parse JSON file."""
        df = pd.read_json(path, orient='records')
        return df
    
    def _validate_dataframe(self, df: pd.DataFrame):
        """
        Validate DataFrame structure and content.
        
        Args:
            df: DataFrame to validate
            
        Raises:
            BatchParserError: If validation fails
        """
        if df.empty:
            raise BatchParserError("File contains no data")
        
        # Check for required columns
        missing_required = set(self.required_columns) - set(df.columns)
        if missing_required:
            raise BatchParserError(f"Missing required columns: {missing_required}")
        
        # Check for at least one sensor column
        has_sensor_column = any(col in df.columns for col in self.optional_columns)
        if not has_sensor_column:
            raise BatchParserError(f"File must contain at least one sensor column: {self.optional_columns}")
        
        # Validate each row
        all_columns = self.required_columns + [col for col in self.optional_columns if col in df.columns]
        is_valid, errors = DataValidator.validate_batch_dataframe(df, all_columns)
        
        if not is_valid:
            error_msg = f"Data validation failed:\n" + "\n".join(errors[:10])  # Show first 10 errors
            if len(errors) > 10:
                error_msg += f"\n... and {len(errors) - 10} more errors"
            raise BatchParserError(error_msg)
    
    def convert_to_records(self, df: pd.DataFrame, data_source: str) -> List[Dict]:
        """
        Convert DataFrame to list of records for database insertion.
        
        Args:
            df: Validated DataFrame
            data_source: Data source type (CSV, EXCEL, JSON)
            
        Returns:
            List of record dicts
        """
        records = []
        
        for _, row in df.iterrows():
            record = {
                "machine_id": str(row["machine_id"]),
                "timestamp": pd.to_datetime(row["timestamp"]),
                "vibration_hz": float(row["vibration_hz"]) if "vibration_hz" in row and pd.notna(row["vibration_hz"]) else None,
                "temperature_c": float(row["temperature_c"]) if "temperature_c" in row and pd.notna(row["temperature_c"]) else None,
                "pressure_bar": float(row["pressure_bar"]) if "pressure_bar" in row and pd.notna(row["pressure_bar"]) else None,
                "data_source": data_source
            }
            records.append(record)
        
        logger.info(f"Converted {len(records)} records for database insertion")
        return records
    
    def get_file_info(self, file_path: str) -> Dict[str, any]:
        """
        Get information about a file without parsing it.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dict with file information
        """
        path = Path(file_path)
        
        if not path.exists():
            raise BatchParserError(f"File not found: {file_path}")
        
        ext = path.suffix.lower()
        
        info = {
            "filename": path.name,
            "extension": ext,
            "size_bytes": path.stat().st_size,
            "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
            "is_supported": ext in ALLOWED_FILE_EXTENSIONS,
            "data_source": ext.replace(".", "").upper() if ext in ALLOWED_FILE_EXTENSIONS else None
        }
        
        return info
    
    @staticmethod
    def create_template_csv(output_path: str):
        """
        Create a template CSV file with proper structure.
        
        Args:
            output_path: Path where template will be saved
        """
        template_data = pd.DataFrame({
            "machine_id": ["MACHINE-001", "MACHINE-001", "MACHINE-002"],
            "timestamp": pd.date_range(start="2024-01-01", periods=3, freq="1min"),
            "vibration_hz": [450.5, 150.2, 380.7],
            "temperature_c": [65.3, 68.1, 62.9],
            "pressure_bar": [45.2, 47.8, 43.5]
        })
        
        template_data.to_csv(output_path, index=False)
        logger.info(f"Template CSV created at {output_path}")
    
    @staticmethod
    def create_template_excel(output_path: str):
        """
        Create a template Excel file with proper structure.
        
        Args:
            output_path: Path where template will be saved
        """
        template_data = pd.DataFrame({
            "machine_id": ["MACHINE-001", "MACHINE-001", "MACHINE-002"],
            "timestamp": pd.date_range(start="2024-01-01", periods=3, freq="1min"),
            "vibration_hz": [450.5, 150.2, 380.7],
            "temperature_c": [65.3, 68.1, 62.9],
            "pressure_bar": [45.2, 47.8, 43.5]
        })
        
        template_data.to_excel(output_path, index=False, engine='openpyxl')
        logger.info(f"Template Excel created at {output_path}")
    
    @staticmethod
    def create_template_json(output_path: str):
        """
        Create a template JSON file with proper structure.
        
        Args:
            output_path: Path where template will be saved
        """
        template_data = [
            {
                "machine_id": "MACHINE-001",
                "timestamp": "2024-01-01T00:00:00",
                "vibration_hz": 450.5,
                "temperature_c": 65.3,
                "pressure_bar": 45.2
            },
            {
                "machine_id": "MACHINE-001",
                "timestamp": "2024-01-01T00:01:00",
                "vibration_hz": 150.2,
                "temperature_c": 68.1,
                "pressure_bar": 47.8
            },
            {
                "machine_id": "MACHINE-002",
                "timestamp": "2024-01-01T00:02:00",
                "vibration_hz": 380.7,
                "temperature_c": 62.9,
                "pressure_bar": 43.5
            }
        ]
        
        import json
        with open(output_path, 'w') as f:
            json.dump(template_data, f, indent=2)
        
        logger.info(f"Template JSON created at {output_path}")
