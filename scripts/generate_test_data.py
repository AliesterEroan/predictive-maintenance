"""
Test data generator for the Industry 4.0 Predictive Maintenance System.
Generates sample CSV, Excel, and JSON files for batch upload testing.
"""

import pandas as pd
from datetime import datetime, timedelta
import random
from pathlib import Path


def generate_test_data(output_dir: str = "tests/fixtures", num_samples: int = 100):
    """
    Generate test data files in multiple formats.
    
    Args:
        output_dir: Directory to save test files
        num_samples: Number of samples to generate
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Generating {num_samples} test samples...")
    
    # Generate data
    machines = ["MACHINE-001", "MACHINE-002", "MACHINE-003", "MACHINE-004", "MACHINE-005"]
    data = []
    
    start_time = datetime.utcnow() - timedelta(days=1)
    
    for i in range(num_samples):
        timestamp = start_time + timedelta(minutes=i * 10)
        machine_id = random.choice(machines)
        
        # Generate sensor readings
        vibration = random.uniform(300, 600)
        temperature = random.uniform(50, 80)
        pressure = random.uniform(30, 60)
        
        # Add some anomalies
        if random.random() < 0.1:
            vibration += random.uniform(200, 300)
            temperature += random.uniform(20, 30)
        
        data.append({
            "machine_id": machine_id,
            "timestamp": timestamp.isoformat(),
            "vibration_hz": round(vibration, 2),
            "temperature_c": round(temperature, 2),
            "pressure_bar": round(pressure, 2)
        })
    
    df = pd.DataFrame(data)
    
    # Save as CSV
    csv_path = output_path / "test_data.csv"
    df.to_csv(csv_path, index=False)
    print(f"  [OK] CSV saved: {csv_path}")
    
    # Save as Excel
    excel_path = output_path / "test_data.xlsx"
    df.to_excel(excel_path, index=False, engine='openpyxl')
    print(f"  [OK] Excel saved: {excel_path}")
    
    # Save as JSON
    json_path = output_path / "test_data.json"
    df.to_json(json_path, orient='records', indent=2)
    print(f"  [OK] JSON saved: {json_path}")
    
    print("\nTest data generation completed!")
    return df


if __name__ == "__main__":
    generate_test_data()
