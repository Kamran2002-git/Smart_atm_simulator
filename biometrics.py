from tkinter import messagebox
import cv2
import numpy as np
import random
import time
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class BiometricScanner:
    def __init__(self, simulation_mode=True):
        self.simulation_mode = simulation_mode
        self.camera = None
        
    def initialize_camera(self):
        """Initialize camera for iris scanning"""
        if not self.simulation_mode:
            try:
                self.camera = cv2.VideoCapture(0)
                return self.camera.isOpened()
            except Exception:
                return False
        return True
    
    def release_camera(self):
        """Release camera resources"""
        if self.camera:
            self.camera.release()
    
    def capture_iris(self):
        """Capture iris image"""
        if self.simulation_mode:
            # Simulate iris capture with a gradient pattern
            width, height = 640, 480
            image = np.zeros((height, width, 3), dtype=np.uint8)
            center = (width//2, height//2)
            
            # Create a circular gradient pattern
            for y in range(height):
                for x in range(width):
                    distance = np.sqrt((x - center[0])**2 + (y - center[1])**2)
                    value = int(255 * (1 - min(distance/200, 1)))
                    image[y, x] = [value, value, value]
            
            # Add random patterns to simulate iris texture
            noise = np.random.normal(0, 25, (height, width, 3)).astype(np.uint8)
            image = cv2.add(image, noise)
            
            # Add a circular mask
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.circle(mask, center, 100, 255, -1)
            image = cv2.bitwise_and(image, image, mask=mask)
            
            return True, image
        else:
            if not self.camera:
                return False, None
            
            ret, frame = self.camera.read()
            if not ret:
                return False, None
            
            # Convert to grayscale for iris detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(eyes) > 0:
                x, y, w, h = eyes[0]
                roi = frame[y:y+h, x:x+w]
                return True, roi
            
            return False, None

    def scan_fingerprint(self):
        """Simulate fingerprint scanning"""
        if self.simulation_mode:
            # Create a simulated fingerprint pattern
            width, height = 320, 480
            image = np.zeros((height, width), dtype=np.uint8)
            
            # Generate random ridge patterns
            for _ in range(50):
                pt1 = (random.randint(0, width), random.randint(0, height))
                pt2 = (random.randint(0, width), random.randint(0, height))
                cv2.line(image, pt1, pt2, 255, 2)
            
            # Add noise to make it look more realistic
            noise = np.random.normal(0, 25, (height, width)).astype(np.uint8)
            image = cv2.add(image, noise)
            
            # Add fingerprint outline
            margin = 40
            cv2.ellipse(image, 
                       (width//2, height-margin),
                       (width//3, height//2),
                       0, 0, 180, 255, 2)
            
            return True, image
        else:
            # Real fingerprint scanning code would go here
            return False, None

class BiometricRegistrationWindow(tk.Toplevel):
    def __init__(self, parent, on_complete):
        super().__init__(parent)
        self.title("Biometric Registration")
        self.scanner = BiometricScanner()
        self.on_complete = on_complete
        self.fingerprint_data = None
        self.iris_data = None
        self.fingerprint_attempts = 0
        self.iris_attempts = 0
        self.max_attempts = 3  # Maximum attempts per method
        
        # Window setup
        width = 800
        height = 600
        x = parent.winfo_x() + (parent.winfo_width() - width) // 2
        y = parent.winfo_y() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI for biometric registration"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill=BOTH, expand=YES)
        
        # Header
        ttk.Label(
            container,
            text="Biometric Registration",
            font=("Helvetica", 24, "bold")
        ).pack(pady=20)
        
        # Biometric options
        options_frame = ttk.Frame(container)
        options_frame.pack(pady=20)
        
        # Fingerprint frame
        self.fingerprint_frame = ttk.LabelFrame(
            options_frame,
            text="Fingerprint Registration",
            padding=20
        )
        self.fingerprint_frame.pack(side=LEFT, padx=10, fill=BOTH, expand=YES)
        
        self.fingerprint_canvas = tk.Canvas(
            self.fingerprint_frame,
            width=320,
            height=480,
            bg='black'
        )
        self.fingerprint_canvas.pack(pady=10)
        
        ttk.Button(
            self.fingerprint_frame,
            text="Scan Fingerprint",
            command=self.scan_fingerprint,
            style='primary.TButton'
        ).pack(pady=10)
        
        # Iris frame
        self.iris_frame = ttk.LabelFrame(
            options_frame,
            text="Iris Registration",
            padding=20
        )
        self.iris_frame.pack(side=LEFT, padx=10, fill=BOTH, expand=YES)
        
        self.iris_canvas = tk.Canvas(
            self.iris_frame,
            width=320,
            height=480,
            bg='black'
        )
        self.iris_canvas.pack(pady=10)
        
        ttk.Button(
            self.iris_frame,
            text="Scan Iris",
            command=self.scan_iris,
            style='primary.TButton'
        ).pack(pady=10)
        
        # Status label
        self.status_label = ttk.Label(
            container,
            text="Please complete both biometric scans",
            font=("Helvetica", 12)
        )
        self.status_label.pack(pady=20)
        
        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.pack(pady=20)
        
        self.complete_btn = ttk.Button(
            btn_frame,
            text="Complete Registration",
            command=self.complete_registration,
            state=DISABLED,
            style='success.TButton'
        )
        self.complete_btn.pack(side=LEFT, padx=10)
        
        ttk.Button(
            btn_frame,
            text="Cancel",
            command=self.cancel_registration,
            style='danger.TButton'
        ).pack(side=LEFT, padx=10)
    def __init__(self, parent, on_complete, login_type="both"):
        super().__init__(parent)
        self.title("Biometric Authentication")
        self.scanner = BiometricScanner()
        self.on_complete = on_complete
        self.login_type = login_type
        self.fingerprint_attempts = 0
        self.iris_attempts = 0
        self.max_attempts = 3  # Maximum attempts per method
        
        # Window setup
        width = 400
        height = 600
        x = parent.winfo_x() + (parent.winfo_width() - width) // 2
        y = parent.winfo_y() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the UI for biometric authentication"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill=BOTH, expand=YES)
        
        # Header
        ttk.Label(
            container,
            text="Biometric Authentication",
            font=("Helvetica", 24, "bold")
        ).pack(pady=20)
        
        # Scan frame
        self.scan_frame = ttk.LabelFrame(
            container,
            text="Place your finger or look at the camera",
            padding=20
        )
        self.scan_frame.pack(pady=20, fill=BOTH, expand=YES)
        
        self.scan_canvas = tk.Canvas(
            self.scan_frame,
            width=320,
            height=480,
            bg='black'
        )
        self.scan_canvas.pack(pady=10)
        
        # Status label
        self.status_label = ttk.Label(
            container,
            text="Waiting for biometric input...",
            font=("Helvetica", 12)
        )
        self.status_label.pack(pady=20)
        
        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.pack(pady=20)
        
        if self.login_type in ["fingerprint", "both"]:
            ttk.Button(
                btn_frame,
                text="Scan Fingerprint",
                command=self.scan_fingerprint,
                style='primary.TButton'
            ).pack(side=LEFT, padx=5)
        
        if self.login_type in ["iris", "both"]:
            ttk.Button(
                btn_frame,
                text="Scan Iris",
                command=self.scan_iris,
                style='primary.TButton'
            ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Cancel",
            command=self.cancel_login,
            style='danger.TButton'
        ).pack(side=LEFT, padx=5)
    
    def scan_fingerprint(self):
        """Perform fingerprint scanning"""
        if self.fingerprint_attempts >= self.max_attempts:
            if self.login_type == "both":
                self.show_fallback_message("fingerprint")
            else:
                messagebox.showerror("Error", "Fingerprint authentication failed. Please try again later.")
            return
            
        self.fingerprint_attempts += 1
        self.scanning_animation(self.scan_canvas)
        self.after(2000, self._complete_fingerprint_scan)
    
    def _complete_fingerprint_scan(self):
        """Complete the fingerprint scanning process"""
        success, image = self.scanner.scan_fingerprint()
        if success:
            # Convert OpenCV image to PhotoImage
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            image = Image.fromarray(image)
            photo = ImageTk.PhotoImage(image)
            
            # Update canvas
            self.scan_canvas.create_image(
                160, 240,  # center of canvas
                image=photo
            )
            self.scan_canvas.image = photo  # keep a reference
            
            self.status_label.config(text="Processing fingerprint...")
            self.after(1000, lambda: self.complete_login("fingerprint"))
    
    def scan_iris(self):
        """Perform iris scanning"""
        if self.iris_attempts >= self.max_attempts:
            if self.login_type == "both":
                self.show_fallback_message("iris")
            else:
                messagebox.showerror("Error", "Iris authentication failed. Please try again later.")
            return
            
        self.iris_attempts += 1
        self.scanning_animation(self.iris_canvas)
        self.after(2000, self._complete_iris_scan)
    
    def _complete_iris_scan(self):
        """Complete the iris scanning process"""
        success, image = self.scanner.capture_iris()
        self.scanner.release_camera()
        
        if success:
            # Convert OpenCV image to PhotoImage
            if len(image.shape) == 2:  # grayscale
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            image = Image.fromarray(image)
            photo = ImageTk.PhotoImage(image)
            
            # Update canvas
            self.scan_canvas.create_image(
                160, 240,  # center of canvas
                image=photo
            )
            self.scan_canvas.image = photo  # keep a reference
            
            self.status_label.config(text="Processing iris scan...")
            self.after(1000, lambda: self.complete_login("iris"))
    
    def scanning_animation(self, canvas):
        """Show scanning animation on canvas"""
        canvas.delete("all")
        
        def animate_scan(pos=0):
            canvas.delete("scan_line")
            canvas.create_line(
                0, pos,
                320, pos,
                fill="#00ff00",
                width=2,
                tags="scan_line"
            )
            
            if pos < 480:
                self.after(10, lambda: animate_scan(pos + 2))
        
        animate_scan()
    
    def show_fallback_message(self, failed_method):
        """Show message about failed method and suggest alternative"""
        other_method = "iris scan" if failed_method == "fingerprint" else "fingerprint scan"
        msg = f"{failed_method.title()} authentication failed after {self.max_attempts} attempts.\n\nPlease try {other_method} instead."
        messagebox.showwarning("Try Alternative Method", msg)
        
        # Automatically switch to the other method's tab
        if failed_method == "fingerprint":
            self.notebook.select(1)  # Switch to iris tab
        else:
            self.notebook.select(0)  # Switch to fingerprint tab
    
    def complete_login(self, method):
        """Complete the login process"""
        if (method == "fingerprint" and self.fingerprint_attempts >= self.max_attempts) or \
           (method == "iris" and self.iris_attempts >= self.max_attempts):
            if self.login_type == "both":
                other_method = "iris" if method == "fingerprint" else "fingerprint"
                self.show_fallback_message(method)
            else:
                messagebox.showerror("Error", f"{method.title()} authentication failed")
            return
            
        self.on_complete(method)
        self.destroy()
    
    def cancel_login(self):
        """Cancel the login process"""
        self.scanner.release_camera()
        self.on_complete(None)
        self.destroy()
