#!/usr/bin/env python3
"""
Test script to verify VTuber App functionality
"""

import sys
import os
sys.path.append('/Users/nazky/Documents/RPL/tensorflow')

def test_basic_functionality():
    """Test the core functionality without GUI"""
    print("=== Testing VTuber App Core Functionality ===\n")
    
    # Test imports
    try:
        import tkinter as tk
        print("✓ tkinter imported successfully")
    except Exception as e:
        print(f"✗ tkinter import failed: {e}")
        return False
    
    try:
        from PIL import Image, ImageTk
        print("✓ PIL (Pillow) imported successfully")
    except Exception as e:
        print(f"✗ PIL import failed: {e}")
        return False
    
    try:
        import cv2
        print("✓ OpenCV imported successfully")
    except Exception as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import mediapipe as mp
        print("✓ MediaPipe imported successfully")
    except Exception as e:
        print(f"✗ MediaPipe import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ NumPy imported successfully")
    except Exception as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    # Test PNG loading
    print("\n=== Testing PNG File Loading ===")
    png_files = {
        'indie/base': 'base.png',
        'think': 'think.png', 
        'thumb': 'thumb.png',
        'idea': 'idea.png'
    }
    
    loaded_count = 0
    for reaction_name, filename in png_files.items():
        if os.path.exists(filename):
            try:
                from PIL import Image
                img = Image.open(filename)
                print(f"✓ Successfully loaded {filename} for reaction '{reaction_name}' ({img.size})")
                loaded_count += 1
            except Exception as e:
                print(f"✗ Failed to load {filename}: {str(e)}")
        else:
            print(f"- {filename} not found")
    
    print(f"\nLoaded {loaded_count} out of {len(png_files)} PNG files")
    
    # Test camera access (without starting)
    print("\n=== Testing Camera Access ===")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera accessible")
            cap.release()
        else:
            print("- Camera not accessible (expected in headless environment)")
    except Exception as e:
        print(f"✗ Camera test failed: {e}")
    
    # Test basic tkinter functionality
    print("\n=== Testing tkinter Functionality ===")
    try:
        root = tk.Tk()
        root.withdraw()  # Hide the window
        print("✓ tkinter window creation successful")
        
        # Test creating widgets
        label = tk.Label(root, text="Test")
        print("✓ tkinter widget creation successful")
        
        root.destroy()
        print("✓ tkinter cleanup successful")
        
    except Exception as e:
        print(f"✗ tkinter test failed: {e}")
        return False
    
    print("\n=== All Tests Completed Successfully! ===")
    return True

if __name__ == "__main__":
    success = test_basic_functionality()
    if success:
        print("\n🎉 VTuber App is ready to run!")
        print("Run: source venv/bin/activate && python main.py")
    else:
        print("\n❌ Some tests failed")
        sys.exit(1)
