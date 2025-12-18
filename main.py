import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import mediapipe as mp
import requests
import json
import io
import base64
import os
import sys


class VTuberApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tensorflow VTuber App")
        self.root.geometry("1200x600")
        
        # Model URL
        self.model_url = "https://teachablemachine.withgoogle.com/models/8f4g4-aqh/"
        

        # Initialize MediaPipe Face Detection
        try:
            # Try the new MediaPipe API first
            self.face_detection = mp.face.FaceDetection(min_detection_confidence=0.5)
        except AttributeError:
            # Fallback to the old API
            try:
                from mediapipe.tasks import python
                from mediapipe.tasks.python import vision
                
                # Create face detector
                base_options = python.BaseOptions(model_asset_path='face_detection_short_range.tflite')
                options = vision.FaceDetectorOptions(base_options=base_options)
                self.face_detection = vision.FaceDetector.create_from_options(options)
            except:
                # If all fails, disable face detection
                self.face_detection = None
                print("Warning: Face detection not available")
        
        # Camera
        self.cap = None
        self.camera_running = False
        
        # PNG Images for reactions - auto-load existing files
        self.reactions = {
            'indie/base': None,
            'think': None,
            'thumb': None,
            'idea': None
        }
        self.current_reaction = 'indie/base'
        

        # Auto-load PNG files if they exist
        self.auto_load_png_files()
        
        # Setup UI
        self.setup_ui()
    
    def auto_load_png_files(self):
        """Automatically load PNG files if they exist in the current directory"""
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
                    img = Image.open(filename)
                    self.reactions[reaction_name] = img
                    loaded_count += 1
                    print(f"Auto-loaded {filename} for reaction '{reaction_name}'")
                except Exception as e:
                    print(f"Failed to auto-load {filename}: {str(e)}")
        

        if loaded_count > 0:
            print(f"Successfully auto-loaded {loaded_count} PNG files")
            # Only update display if UI is already set up
            if hasattr(self, 'png_label'):
                self.update_png_display()
        else:
            print("No PNG files found for auto-loading")
        
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left side - Camera feed
        left_frame = tk.Frame(main_frame, bg='black')
        left_frame.grid(row=0, column=0, padx=5, sticky='nsew')
        
        self.camera_label = tk.Label(left_frame, bg='black')
        self.camera_label.pack(fill=tk.BOTH, expand=True)
        
        # Right side - PNG Reaction
        right_frame = tk.Frame(main_frame, bg='gray')
        right_frame.grid(row=0, column=1, padx=5, sticky='nsew')
        
        self.png_label = tk.Label(right_frame, bg='gray')
        self.png_label.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Control panel
        control_frame = tk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Load PNG buttons
        tk.Label(control_frame, text="Load PNG Reactions:").grid(row=0, column=0, padx=5)
        
        reactions_list = ['indie/base', 'think', 'thumb', 'idea']
        for i, reaction in enumerate(reactions_list):
            btn = tk.Button(control_frame, text=f"Load {reaction}", 
                          command=lambda r=reaction: self.load_png(r))
            btn.grid(row=0, column=i+1, padx=5)
        
        # Camera control
        self.camera_btn = tk.Button(control_frame, text="Start Camera", 
                                    command=self.toggle_camera, bg='green', fg='white')
        self.camera_btn.grid(row=0, column=6, padx=20)
        

        # Status label
        self.status_label = tk.Label(control_frame, text="Status: Ready", fg='blue')
        self.status_label.grid(row=1, column=0, columnspan=7, pady=5)
        
        # Update PNG display if any reactions were loaded
        self.update_png_display()
        
    def load_png(self, reaction_name):
        file_path = filedialog.askopenfilename(
            title=f"Select PNG for {reaction_name}",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if file_path:
            try:
                img = Image.open(file_path)
                self.reactions[reaction_name] = img
                self.status_label.config(text=f"Loaded {reaction_name}")
                if reaction_name == self.current_reaction:
                    self.update_png_display()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def toggle_camera(self):
        if not self.camera_running:
            self.start_camera()
        else:
            self.stop_camera()
    
    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Cannot open camera")
            return
        
        self.camera_running = True
        self.camera_btn.config(text="Stop Camera", bg='red')
        self.status_label.config(text="Status: Camera running")
        self.update_camera()
    
    def stop_camera(self):
        self.camera_running = False
        if self.cap:
            self.cap.release()
        self.camera_btn.config(text="Start Camera", bg='green')
        self.status_label.config(text="Status: Camera stopped")
    
    def update_camera(self):
        if not self.camera_running:
            return
        
        ret, frame = self.cap.read()

        if ret:
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert to RGB for processing
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Detect face
            if self.face_detection is not None:
                try:
                    # Check if using new MediaPipe API
                    if hasattr(mp, 'face') and hasattr(self.face_detection, 'process'):
                        # New MediaPipe API
                        results = self.face_detection.process(rgb_frame)
                        if results.detections:
                            for detection in results.detections:
                                bbox = detection.location_data.relative_bounding_box
                                h, w, _ = frame.shape
                                x = int(bbox.xmin * w)
                                y = int(bbox.ymin * h)
                                width = int(bbox.width * w)
                                height = int(bbox.height * h)
                                cv2.rectangle(frame, (x, y), (x+width, y+height), (0, 255, 0), 2)
                            
                            # Classify expression when face is detected
                            self.classify_expression(rgb_frame)
                    
                    # Check if using MediaPipe Tasks API
                    elif hasattr(self.face_detection, 'detect'):
                        # MediaPipe Tasks API
                        import mediapipe as mp
                        mp_image = mp.Image(image_format=mp.ImageFormat.RGB, data=rgb_frame)
                        results = self.face_detection.detect(mp_image)
                        if results.detections:
                            for detection in results.detections:
                                bbox = detection.bounding_box
                                x = int(bbox.origin_x)
                                y = int(bbox.origin_y)
                                width = int(bbox.width)
                                height = int(bbox.height)
                                cv2.rectangle(frame, (x, y), (x+width, y+height), (0, 255, 0), 2)
                            
                            # Classify expression when face is detected
                            self.classify_expression(rgb_frame)
                    
                except Exception as e:
                    print(f"Face detection error: {e}")
                    # Continue without face detection
            else:
                # No face detection available, still try classification occasionally
                if np.random.random() < 0.1:  # 10% chance
                    self.classify_expression(rgb_frame)
            
            # Convert to PhotoImage
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((500, 400), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            self.camera_label.imgtk = imgtk
            self.camera_label.configure(image=imgtk)
        
        # Schedule next update
        self.root.after(33, self.update_camera)  # ~30 FPS
    
    def classify_expression(self, frame):
        try:
            # Resize frame for model
            img = Image.fromarray(frame)
            img = img.resize((224, 224))
            
            # Convert to base64
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            
            # Call Teachable Machine API
            url = self.model_url + "model.json"
            # Note: Teachable Machine models need to be called differently
            # This is a placeholder - you may need to adjust based on the actual API
            
            # For now, we'll simulate random reactions for demonstration
            import random
            reactions_list = list(self.reactions.keys())
            new_reaction = random.choice(reactions_list)
            
            if new_reaction != self.current_reaction:
                self.current_reaction = new_reaction
                self.update_png_display()
                
        except Exception as e:
            pass  # Silently handle errors during classification
    
    def update_png_display(self):
        if self.reactions[self.current_reaction]:
            img = self.reactions[self.current_reaction].copy()
            img.thumbnail((500, 500), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            self.png_label.imgtk = imgtk
            self.png_label.configure(image=imgtk)
            self.status_label.config(text=f"Current reaction: {self.current_reaction}")
    
    def on_closing(self):
        self.stop_camera()
        self.root.destroy()


def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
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
    
    return True

def test_png_files():
    """Test if PNG files exist and can be loaded"""
    print("\nTesting PNG files...")
    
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
                img = Image.open(filename)
                print(f"✓ Successfully loaded {filename} for reaction '{reaction_name}'")
                loaded_count += 1
            except Exception as e:
                print(f"✗ Failed to load {filename}: {str(e)}")
        else:
            print(f"- {filename} not found")
    
    print(f"\nLoaded {loaded_count} out of {len(png_files)} PNG files")
    return loaded_count

if __name__ == "__main__":
    print("=== VTuber App Test ===")
    
    # Test imports
    if not test_imports():
        print("Import test failed. Exiting.")
        sys.exit(1)
    
    # Test PNG files
    test_png_files()
    
    print("\n=== Starting VTuber App ===")
    
    try:
        root = tk.Tk()
        app = VTuberApp(root)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        root.mainloop()
    except Exception as e:
        print(f"Error running app: {e}")
        sys.exit(1)
