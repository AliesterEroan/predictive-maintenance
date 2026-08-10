"""
One-time script to generate inverted PNG icons for dark mode.
Scans all base PNG icons in assets/images/ and creates _inverted.png variants.
"""

import os
from pathlib import Path
from PIL import Image, ImageOps

def generate_inverted_icons():
    """Generate inverted versions of all PNG icons in assets/images/."""
    
    # Path to assets/images directory
    assets_dir = Path(__file__).parent.parent / "assets" / "images"
    
    if not assets_dir.exists():
        print(f"Error: Assets directory not found: {assets_dir}")
        return
    
    print(f"Scanning for PNG icons in: {assets_dir}")
    
    # Get all PNG files (excluding already inverted ones)
    png_files = [f for f in assets_dir.glob("*.png") if not f.name.endswith("_inverted.png")]
    
    if not png_files:
        print("No PNG icons found to process.")
        return
    
    print(f"Found {len(png_files)} PNG icons to process.")
    
    # Process each icon
    for icon_file in png_files:
        try:
            # Load the original icon
            img = Image.open(icon_file)
            
            # Invert the image
            if img.mode == 'RGBA':
                r, g, b, a = img.split()
                rgb = Image.merge('RGB', (r, g, b))
                inverted_rgb = ImageOps.invert(rgb)
                inverted_img = Image.merge('RGBA', inverted_rgb.split() + (a,))
            else:
                inverted_img = ImageOps.invert(img)
            
            # Create output filename with _inverted suffix
            output_name = icon_file.stem + "_inverted" + icon_file.suffix
            output_path = assets_dir / output_name
            
            # Save the inverted version
            inverted_img.save(output_path)
            print(f"✓ Generated: {output_name}")
            
        except Exception as e:
            print(f"✗ Error processing {icon_file.name}: {e}")
    
    print("\n✅ Inverted icon generation completed!")
    print(f"Check {assets_dir} for _inverted.png files.")

if __name__ == "__main__":
    generate_inverted_icons()
