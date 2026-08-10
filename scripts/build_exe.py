"""
Build script for packaging the Industry 4.0 Predictive Maintenance System as an EXE.
Uses PyInstaller to create a standalone executable.
"""

import os
import sys
import subprocess
from pathlib import Path

def build_exe():
    """Build the desktop GUI as a standalone EXE using PyInstaller."""
    
    print("=" * 60)
    print("Building Industry 4.0 Predictive Maintenance System EXE")
    print("=" * 60)
    
    # Get project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Check for icon
    icon_path = "assets/images/maintenance.png"
    if not Path(icon_path).exists():
        print(f"Warning: Icon not found at {icon_path}")
        icon_path = None
    else:
        print(f"Using icon: {icon_path}")
    
    # PyInstaller command with XGBoost DLL collection
    pyinstaller_cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name=PredictiveMaintenanceSystem",
        "--add-data=config;config",
        "--add-data=ml_pipeline/models;ml_pipeline/models",
        "--add-data=assets;assets",
        "--add-data=data;data",
        "--hidden-import=customtkinter",
        "--hidden-import=PIL",
        "--hidden-import=PIL.Image",
        "--hidden-import=pandas",
        "--hidden-import=numpy",
        "--hidden-import=sklearn",
        "--hidden-import=sklearn.ensemble",
        "--hidden-import=sklearn.model_selection",
        "--hidden-import=sklearn.metrics",
        "--hidden-import=sklearn.preprocessing",
        "--hidden-import=xgboost",
        "--hidden-import=xgboost.core",
        "--hidden-import=sqlalchemy",
        "--hidden-import=sqlalchemy.orm",
        "--hidden-import=pymysql",
        "--hidden-import=openai",
        "--hidden-import=dotenv",
        "--collect-binaries=xgboost",
        "--collect-data=xgboost",
        "--collect-binaries=sklearn",
        "--collect-data=sklearn",
        "desktop_gui/main.py"
    ]
    
    if icon_path:
        pyinstaller_cmd.insert(4, f"--icon={icon_path}")
    
    print("\nRunning PyInstaller command:")
    print(" ".join(pyinstaller_cmd))
    print()
    
    try:
        # Run PyInstaller
        result = subprocess.run(pyinstaller_cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        
        print("\n" + "=" * 60)
        print("Build completed successfully!")
        print("=" * 60)
        print(f"\nEXE location: {project_root / 'dist' / 'PredictiveMaintenanceSystem.exe'}")
        
    except subprocess.CalledProcessError as e:
        print("\n" + "=" * 60)
        print("Build failed!")
        print("=" * 60)
        print(f"Error: {e.stderr}")
        print(f"Output: {e.stdout}")
        sys.exit(1)
    except FileNotFoundError:
        print("\n" + "=" * 60)
        print("PyInstaller not found!")
        print("=" * 60)
        print("Please install PyInstaller: pip install pyinstaller")
        sys.exit(1)
    except Exception as e:
        print("\n" + "=" * 60)
        print("Build failed with unexpected error!")
        print("=" * 60)
        print(f"Error: {e}")
        sys.exit(1)


def create_icon():
    """Create a simple icon file if it doesn't exist."""
    from PIL import Image, ImageDraw
    
    icon_path = Path("assets/images/icon.ico")
    icon_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not icon_path.exists():
        print("Creating icon file...")
        
        # Create a simple icon
        img = Image.new('RGBA', (256, 256), (15, 17, 21, 255))  # Dark background
        draw = ImageDraw.Draw(img)
        
        # Draw a simple gear/maintenance symbol
        draw.ellipse([50, 50, 206, 206], fill=(208, 242, 53, 255))  # Neon green circle
        draw.ellipse([80, 80, 176, 176], fill=(15, 17, 21, 255))  # Inner circle
        
        # Save as ICO with multiple sizes
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        img.save(icon_path, format='ICO', sizes=sizes)
        
        print(f"Icon created at {icon_path}")


if __name__ == "__main__":
    # Build EXE
    build_exe()
