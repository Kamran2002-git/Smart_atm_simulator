import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from database import ATMDatabase
from voice_assistant import VoiceAssistant
from atm_simulator import ATMSimulator # type: ignore
import os
from dotenv import load_dotenv
from twilio.rest import Client
import random
import time
import threading
from PIL import Image, ImageTk
from biometrics import BiometricRegistrationWindow
import cv2

# Load environment variables
load_dotenv()

class ATMGUI:
    def __init__(self):
        # Initialize window
        self.window = ttk.Window(themename="darkly")
        self.window.title("Secure ATM System")
        
        # Get screen dimensions
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        # Set window to full screen
        self.window.geometry(f"{screen_width}x{screen_height}+0+0")
        self.window.state('zoomed')  # For Windows
        self.window.attributes('-fullscreen', True)  # For Linux/Mac
        
        # Add escape key binding to exit full screen
        self.window.bind('<Escape>', lambda e: self.toggle_fullscreen())
        
        # Add window close handler
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        try:
            # Initialize components
            self.db = ATMDatabase()
            self.atm = ATMSimulator(simulation_mode=True)
            self.voice = VoiceAssistant()
            
            # Initialize Twilio
            self.twilio_client = Client(
                os.getenv('TWILIO_ACCOUNT_SID'),
                os.getenv('TWILIO_AUTH_TOKEN')
            )
            
            # Create main container with padding
            self.main_container = ttk.Frame(self.window, padding=40)
            self.main_container.pack(fill=BOTH, expand=YES)
            
            # Add window controls frame
            self.add_window_controls()
            
            # Initialize current user
            self.current_user = None
            
            # Show welcome screen
            self.show_welcome_screen()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize ATM: {str(e)}")
            self.window.destroy()

    def on_closing(self):
        """Handle window closing"""
        try:
            # Release camera if it's open
            if hasattr(self.atm, 'face_camera') and self.atm.face_camera is not None:
                self.atm.face_camera.release()
                cv2.destroyAllWindows()
            
            # Stop any running threads
            if hasattr(self, 'voice'):
                self.voice.stop()
            
            # Destroy the window
            self.window.destroy()
            
        except Exception as e:
            print(f"Error during cleanup: {e}")
            self.window.destroy()

    def add_window_controls(self):
        """Add window control buttons"""
        # Create a frame for window controls
        control_frame = ttk.Frame(self.window)
        control_frame.pack(side=TOP, fill=X, padx=10, pady=5)
        
        # Minimize button
        ttk.Button(
            control_frame,
            text="−",
            command=self.window.iconify,
            style='secondary.TButton',
            width=3
        ).pack(side=RIGHT, padx=2)
        
        # Fullscreen toggle button
        ttk.Button(
            control_frame,
            text="□",
            command=self.toggle_fullscreen,
            style='secondary.TButton',
            width=3
        ).pack(side=RIGHT, padx=2)
        
        # Close button
        ttk.Button(
            control_frame,
            text="×",
            command=self.on_closing,  # Use on_closing instead of quit
            style='danger.TButton',
            width=3
        ).pack(side=RIGHT, padx=2)

    def toggle_fullscreen(self):
        """Toggle fullscreen mode"""
        self.window.attributes('-fullscreen', not self.window.attributes('-fullscreen'))

    def clear_container(self):
        """Clear all widgets from main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def button_click(self, command, text):
        """Handle button clicks with voice feedback"""
        threading.Thread(target=self.voice.speak, args=(f"Selected {text}",)).start()
        command()

    def show_welcome_screen(self):
        """Display the welcome screen with voice feedback"""
        self.clear_container()
        
        # Add logo or welcome image
        welcome_label = ttk.Label(
            self.main_container,
            text="🏦",  # Bank emoji as logo
            font=("Arial", 48)
        )
        welcome_label.pack(pady=20)
        
        # Welcome message
        ttk.Label(
            self.main_container,
            text="Welcome to Secure ATM",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        # Buttons container
        btn_frame = ttk.Frame(self.main_container)
        btn_frame.pack(pady=20)
        
        # Access Account button
        ttk.Button(
            btn_frame,
            text="Access Account",
            command=lambda: self.button_click(self.show_login_screen, "Access Account"),
            style='primary.TButton',
            width=20
        ).pack(pady=10)
        
        # Register button
        ttk.Button(
            btn_frame,
            text="Register New Account",
            command=lambda: self.button_click(self.show_registration_screen, "Register New Account"),
            style='secondary.TButton',
            width=20
        ).pack(pady=10)
        
        # Quick Balance button
        ttk.Button(
            btn_frame,
            text="Quick Balance Check",
            command=lambda: self.button_click(self.show_quick_balance_screen, "Quick Balance Check"),
            style='info.TButton',
            width=20
        ).pack(pady=10)
        
        # Help button
        ttk.Button(
            btn_frame,
            text="Help & Information",
            command=lambda: self.button_click(self.show_help_screen, "Help and Information"),
            style='warning.TButton',
            width=20
        ).pack(pady=10)
        
        # Exit button
        ttk.Button(
            btn_frame,
            text="Exit",
            command=lambda: self.button_click(self.window.quit, "Exit"),
            style='danger.TButton',
            width=20
        ).pack(pady=10)
        
        # Welcome voice message
        threading.Thread(
            target=self.voice.speak,
            args=("Welcome to the Secure ATM System. Please select an option.",)
        ).start()

    def show_login_screen(self):
        """Display the login screen with biometric options"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="Choose Login Method",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        # Login options container
        btn_frame = ttk.Frame(self.main_container)
        btn_frame.pack(pady=20)
        
        # Phone & PIN login
        ttk.Button(
            btn_frame,
            text="Phone & PIN Login",
            command=lambda: self.button_click(self.show_pin_login_screen, "Phone and PIN Login"),
            style='primary.TButton',
            width=25
        ).pack(pady=10)
        
        # Fingerprint login
        ttk.Button(
            btn_frame,
            text="Fingerprint Login",
            command=lambda: self.button_click(self.show_fingerprint_login, "Fingerprint Login"),
            style='info.TButton',
            width=25
        ).pack(pady=10)
        
        # Face login
        ttk.Button(
            btn_frame,
            text="Face Recognition Login",
            command=lambda: self.button_click(self.show_face_login, "Face Recognition Login"),
            style='success.TButton',
            width=25
        ).pack(pady=10)
        
        # Voice login
        ttk.Button(
            btn_frame,
            text="Voice Recognition Login",
            command=lambda: self.button_click(self.show_voice_login, "Voice Recognition Login"),
            style='warning.TButton',
            width=25
        ).pack(pady=10)
        
        # Back button
        ttk.Button(
            btn_frame,
            text="Back to Main Menu",
            command=lambda: self.button_click(self.show_welcome_screen, "Back to Main Menu"),
            style='secondary.TButton',
            width=25
        ).pack(pady=20)
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Please select your preferred login method.",)
        ).start()
    
    def show_pin_login_screen(self):
        """Display phone and PIN login screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="Phone & PIN Login",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        # Entry fields container
        entry_frame = ttk.Frame(self.main_container)
        entry_frame.pack(pady=20)
        
        # Phone entry
        phone_var = tk.StringVar()
        ttk.Label(entry_frame, text="Phone Number:").pack()
        phone_entry = ttk.Entry(
            entry_frame,
            textvariable=phone_var,
            width=30
        )
        phone_entry.pack(pady=10)
        
        # PIN entry
        pin_var = tk.StringVar()
        ttk.Label(entry_frame, text="PIN:").pack()
        pin_entry = ttk.Entry(
            entry_frame,
            textvariable=pin_var,
            show="*",
            width=30
        )
        pin_entry.pack(pady=10)
        
        # Login button
        ttk.Button(
            self.main_container,
            text="Login",
            command=lambda: self.login_with_pin(phone_var.get(), pin_var.get()),
            style='primary.TButton',
            width=20
        ).pack(pady=20)
        
        # Back button
        ttk.Button(
            self.main_container,
            text="Back",
            command=lambda: self.button_click(self.show_login_screen, "Back"),
            style='secondary.TButton',
            width=20
        ).pack()
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Please enter your phone number and PIN to login.",)
        ).start()
    
    def show_fingerprint_login(self):
        """Display fingerprint login screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="Fingerprint Login",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        ttk.Label(
            self.main_container,
            text="Place your finger on the scanner",
            font=("Arial", 14)
        ).pack(pady=20)
        
        # Scan button
        ttk.Button(
            self.main_container,
            text="Start Scan",
            command=lambda: self.login_with_fingerprint(),
            style='primary.TButton',
            width=20
        ).pack(pady=20)
        
        # Back button
        ttk.Button(
            self.main_container,
            text="Back",
            command=lambda: self.button_click(self.show_login_screen, "Back"),
            style='secondary.TButton',
            width=20
        ).pack()
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Please place your finger on the scanner and click Start Scan.",)
        ).start()
    
    def show_face_login(self):
        """Display face login screen"""
        self.clear_container()
        
        # Initialize attempt counter
        self.attempt_count = 0
        self.max_attempts = 3
        
        # Main frame for face recognition
        face_frame = ttk.Frame(self.main_container)
        face_frame.pack(pady=20)
        
        # Title with icon and subtitle
        title_frame = ttk.Frame(face_frame)
        title_frame.pack(pady=10)
        
        ttk.Label(
            title_frame,
            text="🔒",  # Lock emoji
            font=("Arial", 48)
        ).pack(side=LEFT, padx=10)
        
        title_text = ttk.Frame(title_frame)
        title_text.pack(side=LEFT)
        
        ttk.Label(
            title_text,
            text="Secure Face Authentication",
            font=("Arial", 24, "bold")
        ).pack()
        
        ttk.Label(
            title_text,
            text="Advanced biometric verification system",
            font=("Arial", 12),
            foreground="gray"
        ).pack()
        
        # Security status frame
        security_frame = ttk.LabelFrame(face_frame, text="Security Status", padding=10)
        security_frame.pack(pady=10, fill=X, padx=20)
        
        self.security_status = ttk.Label(
            security_frame,
            text="System Ready",
            font=("Arial", 12),
            foreground="green"
        )
        self.security_status.pack()
        
        # Attempt counter
        self.attempt_label = ttk.Label(
            security_frame,
            text=f"Attempts remaining: {self.max_attempts - self.attempt_count}",
            font=("Arial", 12),
            foreground="blue"
        )
        self.attempt_label.pack(pady=5)
        
        # Preview frame with border and status
        preview_frame = ttk.LabelFrame(face_frame, text="Live Camera Feed", padding=10)
        preview_frame.pack(pady=10, padx=20)
        
        # Create a label for the camera preview with border
        self.preview_label = ttk.Label(preview_frame)
        self.preview_label.pack()
        
        # Status indicators frame
        status_frame = ttk.Frame(preview_frame)
        status_frame.pack(fill=X, pady=5)
        
        self.face_status = ttk.Label(
            status_frame,
            text="Camera not initialized",
            font=("Arial", 12),
            foreground="gray"
        )
        self.face_status.pack()
        
        # Progress bar for authentication
        self.progress = ttk.Progressbar(
            preview_frame,
            mode='determinate',
            length=300
        )
        self.progress.pack(pady=5)
        
        # Buttons frame with modern styling
        btn_frame = ttk.Frame(face_frame)
        btn_frame.pack(pady=20)
        
        # Start Camera button with icon
        ttk.Button(
            btn_frame,
            text="📷 Start Camera",
            command=lambda: self.start_camera(),
            style='info.TButton',
            width=20
        ).pack(side=LEFT, padx=5)
        
        # Start Recognition button with icon (initially disabled)
        self.recognition_btn = ttk.Button(
            btn_frame,
            text="🔒 Start Authentication",
            command=lambda: self.start_face_recognition(),
            style='primary.TButton',
            width=20,
            state='disabled'
        )
        self.recognition_btn.pack(side=LEFT, padx=5)
        
        # Back button with icon
        ttk.Button(
            btn_frame,
            text="← Back",
            command=lambda: self.button_click(self.show_login_screen, "Back"),
            style='secondary.TButton',
            width=20
        ).pack(side=LEFT, padx=5)
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Welcome to secure face authentication. Please follow the on-screen instructions.",)
        ).start()

    def start_camera(self):
        """Initialize the camera and start preview"""
        try:
            self.face_status.config(text="Initializing camera...")
            self.face_status.update()
            
            # Initialize camera in a separate thread
            threading.Thread(target=self._initialize_camera).start()
            
        except Exception as e:
            self.face_status.config(text=f"Error: {str(e)}")
            self.face_status.update()
            messagebox.showerror("Error", f"Failed to start camera: {str(e)}")

    def _initialize_camera(self):
        """Initialize camera and start preview"""
        try:
            # Initialize camera
            self.atm.face_camera = cv2.VideoCapture(0)
            if not self.atm.face_camera.isOpened():
                raise Exception("Could not open camera")
            
            # Load face detection cascade
            self.atm.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Start preview
            self.face_status.config(text="Camera started. Position yourself in frame.")
            self.face_status.update()
            
            # Enable the correct button if it exists
            if hasattr(self, 'recognition_btn') and self.recognition_btn:
                self.recognition_btn.config(state='normal')
            if hasattr(self, 'registration_btn') and self.registration_btn:
                self.registration_btn.config(state='normal')
            
            # Start preview thread
            threading.Thread(target=self._update_preview).start()
            
        except Exception as e:
            self.face_status.config(text=f"Error: {str(e)}")
            self.face_status.update()
            messagebox.showerror("Error", f"Failed to initialize camera: {str(e)}")

    def _update_preview(self):
        """Update camera preview with enhanced face detection"""
        try:
            while self.atm.face_camera and self.atm.face_camera.isOpened():
                ret, frame = self.atm.face_camera.read()
                if not ret:
                    break
                
                # Convert to grayscale for face detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Detect faces with improved parameters
                faces = self.atm.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30)
                )
                
                # Draw rectangle and add information for each face
                for (x, y, w, h) in faces:
                    # Draw rectangle with gradient effect
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    
                    # Add face information
                    cv2.putText(frame, 'Face Detected', (x, y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    
                    # Add confidence indicator
                    confidence = "High" if w > 100 else "Medium" if w > 50 else "Low"
                    cv2.putText(frame, f'Confidence: {confidence}', (x, y+h+20),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Add system status overlay
                cv2.putText(frame, 'System Active', (10, 30),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Convert frame to PhotoImage
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = cv2.resize(frame, (640, 480))
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                
                if self.preview_label.winfo_exists():
                    self.preview_label.imgtk = imgtk
                    self.preview_label.configure(image=imgtk)
                else:
                    break  # Exit the loop if the widget is gone
                
                # Update status and progress
                if len(faces) > 0:
                    self.face_status.config(
                        text="Face detected! Ready for authentication.",
                        foreground="green"
                    )
                    if hasattr(self, 'progress') and self.progress:
                        self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=50))
                else:
                    self.face_status.config(
                        text="Position yourself in frame",
                        foreground="orange"
                    )
                    if hasattr(self, 'progress') and self.progress:
                        self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
                
                self.face_status.update()
                
        except Exception as e:
            print(f"Preview error: {e}")
        finally:
            if self.atm.face_camera:
                self.atm.face_camera.release()

    def start_face_recognition(self):
        """Start the face recognition process with enhanced feedback"""
        self.face_status.config(
            text="Initializing authentication...",
            foreground="blue"
        )
        self.face_status.update()
        
        # Reset progress
        if hasattr(self, 'progress') and self.progress:
            self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
        
        # Start face recognition in a separate thread
        threading.Thread(target=self.login_with_face).start()

    def login_with_face(self):
        """Handle face login with enhanced security feedback"""
        try:
            # Check if max attempts reached
            if self.attempt_count >= self.max_attempts:
                self.face_status.config(
                    text="Maximum attempts reached. Please try again later.",
                    foreground="red"
                )
                self.face_status.update()
                if hasattr(self, 'progress') and self.progress:
                    self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
                
                threading.Thread(
                    target=self.voice.speak,
                    args=("Maximum attempts reached. Please try again later.",)
                ).start()
                
                # Disable recognition button
                if hasattr(self, 'recognition_btn') and self.recognition_btn:
                    self.recognition_btn.config(state='disabled')
                return
            
            # Update status
            self.face_status.config(
                text="Starting secure authentication...",
                foreground="blue"
            )
            self.face_status.update()
            if hasattr(self, 'progress') and self.progress:
                self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=20))
            
            # Start voice guidance
            threading.Thread(
                target=self.voice.speak,
                args=("Starting secure face authentication. Please look into the camera.",)
            ).start()
            
            # Get face ID (in thread)
            face_id = self.atm.scan_face()
            # Now schedule DB access and GUI update on main thread
            self.window.after(0, lambda: self._handle_face_login(face_id))
        except Exception as e:
            self.face_status.config(
                text=f"Error: {str(e)}",
                foreground="red"
            )
            self.face_status.update()
            if hasattr(self, 'progress') and self.progress:
                self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
            messagebox.showerror("Error", f"Face recognition failed: {str(e)}")

    def _handle_face_login(self, face_id):
        try:
            if face_id:
                self.face_status.config(
                    text="Face detected! Verifying identity...",
                    foreground="blue"
                )
                self.face_status.update()
                if hasattr(self, 'progress') and self.progress:
                    self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=60))
                user = self.db.get_user_by_face(face_id)
                if user:
                    self.current_user = user
                    self.face_status.config(
                        text="Authentication successful!",
                        foreground="green"
                    )
                    self.face_status.update()
                    if hasattr(self, 'progress') and self.progress:
                        self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=100))
                    messagebox.showinfo(
                        "Authentication Successful",
                        f"Welcome back, {user['name']}!\nYour account has been successfully accessed."
                    )
                    threading.Thread(
                        target=self.voice.speak,
                        args=(f"Authentication successful. Welcome back {user['name']}",)
                    ).start()
                    self.preview_label.config(image='')
                    self.preview_label.update()
                    self.show_account_menu()
                else:
                    self.attempt_count += 1
                    self.attempt_label.config(
                        text=f"Attempts remaining: {self.max_attempts - self.attempt_count}",
                        foreground="red" if self.attempt_count >= self.max_attempts else "blue"
                    )
                    self.attempt_label.update()
                    self.face_status.config(
                        text=f"Authentication failed: Face not recognized (Attempt {self.attempt_count}/{self.max_attempts})",
                        foreground="red"
                    )
                    self.face_status.update()
                    if hasattr(self, 'progress') and self.progress:
                        self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
                    threading.Thread(
                        target=self.voice.speak,
                        args=(f"Authentication failed. Face not recognized. {self.max_attempts - self.attempt_count} attempts remaining.",)
                    ).start()
                    messagebox.showerror(
                        "Authentication Failed",
                        f"Face not recognized.\nAttempts remaining: {self.max_attempts - self.attempt_count}"
                    )
            else:
                self.attempt_count += 1
                self.attempt_label.config(
                    text=f"Attempts remaining: {self.max_attempts - self.attempt_count}",
                    foreground="red" if self.attempt_count >= self.max_attempts else "blue"
                )
                self.attempt_label.update()
                self.face_status.config(
                    text=f"Authentication failed: No face detected (Attempt {self.attempt_count}/{self.max_attempts})",
                    foreground="red"
                )
                self.face_status.update()
                if hasattr(self, 'progress') and self.progress:
                    self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
                threading.Thread(
                    target=self.voice.speak,
                    args=(f"Authentication failed. No face detected. {self.max_attempts - self.attempt_count} attempts remaining.",)
                ).start()
                messagebox.showerror(
                    "Authentication Failed",
                    f"No face detected.\nAttempts remaining: {self.max_attempts - self.attempt_count}"
                )
        except Exception as e:
            self.face_status.config(
                text=f"Error: {str(e)}",
                foreground="red"
            )
            self.face_status.update()
            if hasattr(self, 'progress') and self.progress:
                self.window.after(0, lambda: self.progress.winfo_exists() and self.progress.configure(value=0))
            messagebox.showerror("Error", f"Face recognition failed: {str(e)}")

    def show_voice_login(self):
        """Display voice login screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="Voice Recognition Login",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        ttk.Label(
            self.main_container,
            text="Click Start and speak the phrase:",
            font=("Arial", 14)
        ).pack(pady=10)
        
        ttk.Label(
            self.main_container,
            text='"The quick brown fox jumps over the lazy dog"',
            font=("Arial", 12, "italic")
        ).pack(pady=10)
        
        # Record button
        ttk.Button(
            self.main_container,
            text="Start Voice Recognition",
            command=lambda: self.login_with_voice(),
            style='primary.TButton',
            width=20
        ).pack(pady=20)
        
        # Back button
        ttk.Button(
            self.main_container,
            text="Back",
            command=lambda: self.button_click(self.show_login_screen, "Back"),
            style='secondary.TButton',
            width=20
        ).pack()
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Please click Start and speak the verification phrase.",)
        ).start()
    
    def login_with_pin(self, phone, pin):
        """Handle phone and PIN login"""
        try:
            user = self.db.get_user_by_phone_pin(phone, pin)
            if user:
                self.current_user = user
                threading.Thread(
                    target=self.voice.speak,
                    args=(f"Welcome back {user['name']}",)
                ).start()
                self.show_account_menu()
            else:
                threading.Thread(
                    target=self.voice.speak,
                    args=("Invalid phone number or PIN. Please try again.",)
                ).start()
                messagebox.showerror("Error", "Invalid phone number or PIN")
        except Exception as e:
            threading.Thread(
                target=self.voice.speak,
                args=("Login failed. Please try again.",)
            ).start()
            messagebox.showerror("Error", str(e))
    
    def login_with_fingerprint(self):
        """Handle fingerprint login"""
        threading.Thread(
            target=self.voice.speak,
            args=("Scanning fingerprint. Please wait.",)
        ).start()
        
        fingerprint_id = self.atm.scan_fingerprint()
        if fingerprint_id:
            user = self.db.get_user_by_fingerprint(fingerprint_id)
            if user:
                self.current_user = user
                threading.Thread(
                    target=self.voice.speak,
                    args=(f"Welcome back {user['name']}",)
                ).start()
                self.show_account_menu()
            else:
                threading.Thread(
                    target=self.voice.speak,
                    args=("Fingerprint not recognized. Please try again.",)
                ).start()
                messagebox.showerror("Error", "Fingerprint not recognized")
        else:
            threading.Thread(
                target=self.voice.speak,
                args=("Fingerprint scan failed. Please try again.",)
            ).start()
            messagebox.showerror("Error", "Fingerprint scan failed")
    
    def login_with_voice(self):
        """Handle voice login"""
        threading.Thread(
            target=self.voice.speak,
            args=("Please speak the verification phrase now.",)
        ).start()
        
        # Simulate voice recognition
        messagebox.showinfo("Voice Recognition", "Click OK after speaking the phrase")
        voice_id = "voice_1"  # In real implementation, this would be actual voice recognition
        
        user = self.db.get_user_by_voice(voice_id)
        if user:
            self.current_user = user
            threading.Thread(
                target=self.voice.speak,
                args=(f"Voice verified. Welcome back {user['name']}",)
            ).start()
            self.show_account_menu()
        else:
            threading.Thread(
                target=self.voice.speak,
                args=("Voice not recognized. Please try again.",)
            ).start()
            messagebox.showerror("Error", "Voice not recognized")
    def show_account_menu(self):
        """Display account menu after successful login"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text=f"Welcome, {self.current_user['name']}",
            font=("Arial", 24, "bold")
        ).pack(pady=20)
        
        # Balance display
        balance_frame = ttk.Frame(self.main_container)
        balance_frame.pack(pady=20)
        
        ttk.Label(
            balance_frame,
            text="Current Balance:",
            font=("Arial", 14)
        ).pack()
        
        ttk.Label(
            balance_frame,
            text=f"${self.current_user['balance']:.2f}",
            font=("Arial", 18, "bold")
        ).pack(pady=5)
        
        # Transaction buttons
        btn_frame = ttk.Frame(self.main_container)
        btn_frame.pack(pady=20)
        
        # Deposit button
        ttk.Button(
            btn_frame,
            text="Deposit",
            command=lambda: self.button_click(self.show_deposit_screen, "Deposit"),
            style='success.TButton',
            width=20
        ).pack(pady=10)
        
        # Withdraw button
        ttk.Button(
            btn_frame,
            text="Withdraw",
            command=lambda: self.button_click(self.show_withdraw_screen, "Withdraw"),
            style='primary.TButton',
            width=20
        ).pack(pady=10)
        
        # Transfer button
        ttk.Button(
            btn_frame,
            text="Transfer",
            command=lambda: self.button_click(self.show_transfer_screen, "Transfer"),
            style='info.TButton',
            width=20
        ).pack(pady=10)
        
        # Transaction History button
        ttk.Button(
            btn_frame,
            text="Transaction History",
            command=lambda: self.button_click(self.show_history_screen, "Transaction History"),
            style='warning.TButton',
            width=20
        ).pack(pady=10)
        
        # Logout button
        ttk.Button(
            btn_frame,
            text="Logout",
            command=lambda: self.button_click(self.logout, "Logout"),
            style='danger.TButton',
            width=20
        ).pack(pady=20)
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=(f"Welcome {self.current_user['name']}. Your current balance is {self.current_user['balance']:.2f} dollars.",)
        ).start()
    
    def logout(self):
        """Handle user logout"""
        self.current_user = None
        threading.Thread(
            target=self.voice.speak,
            args=("Thank you for using our ATM. Goodbye!",)
        ).start()
        self.show_welcome_screen()
        
        # Login options frame
        login_frame = ttk.Frame(self.main_container)
        login_frame.pack(pady=20)
        
        # Phone number entry
        ttk.Label(login_frame, text="Phone Number:").pack(pady=5)
        phone_var = tk.StringVar()
        phone_entry = ttk.Entry(login_frame, textvariable=phone_var)
        phone_entry.pack(pady=5)
        
        # PIN entry
        ttk.Label(login_frame, text="PIN:").pack(pady=5)
        pin_var = tk.StringVar()
        pin_entry = ttk.Entry(login_frame, textvariable=pin_var, show="*")
        pin_entry.pack(pady=5)
        
        def handle_login():
            phone = phone_var.get().strip()
            pin = pin_var.get().strip()
            
            try:
                user = self.db.get_user_by_phone(phone)
                if user and self.db.verify_pin(user['id'], pin):
                    # Generate and send OTP
                    otp = self.generate_and_send_otp(user)
                    if otp:
                        self.show_otp_verification(user, otp)
                else:
                    messagebox.showerror("Error", "Invalid phone number or PIN")
            except ValueError as e:
                messagebox.showerror("Error", str(e))
        
        # Login button
        ttk.Button(
            login_frame,
            text="Login",
            command=handle_login,
            style='primary.TButton',
            width=20
        ).pack(pady=20)
        
        # Back button
        ttk.Button(
            login_frame,
            text="Back",
            command=self.show_welcome_screen,
            style='secondary.TButton',
            width=20
        ).pack(pady=10)

    def show_registration_screen(self):
        """Display the registration screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="New Account Registration",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        # Registration form frame
        form_frame = ttk.Frame(self.main_container)
        form_frame.pack(pady=20)
        
        # Form variables
        name_var = tk.StringVar()
        phone_var = tk.StringVar()
        pin_var = tk.StringVar()
        pin_confirm_var = tk.StringVar()
        initial_balance_var = tk.StringVar()
        
        # Name entry
        ttk.Label(form_frame, text="Full Name:").pack(pady=5)
        ttk.Entry(form_frame, textvariable=name_var).pack(pady=5)
        
        # Phone entry
        ttk.Label(form_frame, text="Phone Number:").pack(pady=5)
        ttk.Entry(form_frame, textvariable=phone_var).pack(pady=5)
        
        # PIN entries
        ttk.Label(form_frame, text="Create 4-digit PIN:").pack(pady=5)
        ttk.Entry(form_frame, textvariable=pin_var, show="*").pack(pady=5)
        
        ttk.Label(form_frame, text="Confirm PIN:").pack(pady=5)
        ttk.Entry(form_frame, textvariable=pin_confirm_var, show="*").pack(pady=5)
        
        # Initial balance entry
        ttk.Label(form_frame, text="Initial Deposit ($):").pack(pady=5)
        ttk.Entry(form_frame, textvariable=initial_balance_var).pack(pady=5)
        
        # Biometric options
        ttk.Label(
            form_frame,
            text="Choose Biometric Authentication:",
            font=("Arial", 12, "bold")
        ).pack(pady=10)
        
        # Biometric options frame
        bio_frame = ttk.Frame(form_frame)
        bio_frame.pack(pady=10)
        
        # Face recognition option
        ttk.Label(
            bio_frame,
            text="Face Recognition:",
            font=("Arial", 10)
        ).pack(pady=5)
        
        ttk.Label(
            bio_frame,
            text="• Look directly into the camera\n• Ensure good lighting\n• Remove any face coverings",
            justify=LEFT
        ).pack(pady=5)
        
        def handle_registration():
            # Validate inputs
            name = name_var.get().strip()
            phone = phone_var.get().strip()
            pin = pin_var.get().strip()
            pin_confirm = pin_confirm_var.get().strip()
            
            try:
                initial_balance = float(initial_balance_var.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount for initial deposit")
                return
            
            # Validation
            if len(name) < 3:
                messagebox.showerror("Error", "Name must be at least 3 characters long")
                return
            
            if not phone.isdigit() or len(phone) < 10:
                messagebox.showerror("Error", "Phone number must be at least 10 digits")
                return
            
            if not pin.isdigit() or len(pin) != 4:
                messagebox.showerror("Error", "PIN must be exactly 4 digits")
                return
            
            if pin != pin_confirm:
                messagebox.showerror("Error", "PINs do not match")
                return
            
            if initial_balance < 10:
                messagebox.showerror("Error", "Initial deposit must be at least $10")
                return
            
            # Store registration data temporarily
            self.temp_registration = {
                'name': name,
                'phone': phone,
                'pin': pin,
                'initial_balance': initial_balance
            }
            
            # Show face registration window
            self.show_face_registration()
        
        # Register button
        ttk.Button(
            form_frame,
            text="Continue to Face Registration",
            command=handle_registration,
            style='primary.TButton',
            width=30
        ).pack(pady=20)
        
        # Back button
        ttk.Button(
            form_frame,
            text="Back",
            command=self.show_welcome_screen,
            style='secondary.TButton',
            width=20
        ).pack(pady=10)
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Please fill in your registration details.",)
        ).start()

    def show_face_registration(self):
        """Display face registration screen"""
        self.clear_container()
        
        # Main frame for face registration
        face_frame = ttk.Frame(self.main_container)
        face_frame.pack(pady=20)
        
        # Title with icon
        title_frame = ttk.Frame(face_frame)
        title_frame.pack(pady=10)
        
        ttk.Label(
            title_frame,
            text="👤",  # Face emoji
            font=("Arial", 48)
        ).pack(side=LEFT, padx=10)
        
        ttk.Label(
            title_frame,
            text="Face Registration",
            font=("Arial", 24, "bold")
        ).pack(side=LEFT)
        
        # Instructions card
        instructions_frame = ttk.LabelFrame(face_frame, text="Instructions", padding=10)
        instructions_frame.pack(pady=10, fill=X, padx=20)
        
        ttk.Label(
            instructions_frame,
            text="1. Click 'Start Camera' to initialize your camera",
            font=("Arial", 12)
        ).pack(anchor=W, pady=2)
        
        ttk.Label(
            instructions_frame,
            text="2. Position yourself in front of the camera",
            font=("Arial", 12)
        ).pack(anchor=W, pady=2)
        
        ttk.Label(
            instructions_frame,
            text="3. Ensure good lighting and remove any face coverings",
            font=("Arial", 12)
        ).pack(anchor=W, pady=2)
        
        ttk.Label(
            instructions_frame,
            text="4. Click 'Start Registration' when ready",
            font=("Arial", 12)
        ).pack(anchor=W, pady=2)
        
        # Status label for feedback
        self.face_status = ttk.Label(
            face_frame,
            text="Camera not started",
            font=("Arial", 12)
        )
        self.face_status.pack(pady=10)
        
        # Preview frame with border
        preview_frame = ttk.LabelFrame(face_frame, text="Camera Preview", padding=10)
        preview_frame.pack(pady=10, padx=20)
        
        # Create a label for the camera preview
        self.preview_label = ttk.Label(preview_frame)
        self.preview_label.pack()
        
        # Buttons frame
        btn_frame = ttk.Frame(face_frame)
        btn_frame.pack(pady=20)
        
        # Start Camera button
        ttk.Button(
            btn_frame,
            text="Start Camera",
            command=lambda: self.start_camera(),
            style='info.TButton',
            width=20
        ).pack(side=LEFT, padx=5)
        
        # Start Registration button (initially disabled)
        self.registration_btn = ttk.Button(
            btn_frame,
            text="Start Registration",
            command=lambda: self.start_face_registration(),
            style='primary.TButton',
            width=20,
            state='disabled'
        )
        self.registration_btn.pack(side=LEFT, padx=5)
        
        # Back button
        ttk.Button(
            btn_frame,
            text="Back",
            command=lambda: self.button_click(self.show_registration_screen, "Back"),
            style='secondary.TButton',
            width=20
        ).pack(side=LEFT, padx=5)
        
        # Voice guidance
        threading.Thread(
            target=self.voice.speak,
            args=("Welcome to face registration. Please follow the instructions on screen.",)
        ).start()

    def start_face_registration(self):
        """Start the face registration process"""
        self.face_status.config(text="Registering face...")
        self.face_status.update()
        
        # Start face registration in a separate thread
        threading.Thread(target=self.register_face).start()

    def register_face(self):
        """Handle face registration"""
        try:
            # Update status
            self.window.after(0, lambda: self.face_status.config(text="Initializing camera..."))
            self.window.after(0, self.face_status.update)
            
            # Start voice guidance
            threading.Thread(
                target=self.voice.speak,
                args=("Please look into the camera for face registration.",)
            ).start()
            
            # Register face (in thread)
            face_id = self.atm.register_face()
            print(f"[DEBUG] register_face: face_id={face_id}")
            # Schedule DB access and GUI update on main thread
            self.window.after(0, lambda: self._handle_face_registration(face_id))
        except Exception as e:
            self.window.after(0, lambda: self.face_status.config(text=f"Error: {str(e)}"))
            self.window.after(0, self.face_status.update)
            self.window.after(0, lambda: messagebox.showerror("Error", f"Face registration failed: {str(e)}"))
            print(f"[DEBUG] register_face: Exception: {e}")

    def _handle_face_registration(self, face_id):
        if face_id:
            self.face_status.config(text="Face registered successfully!")
            self.face_status.update()
            self.complete_registration({'face_id': face_id})
        else:
            self.face_status.config(text="Face registration failed")
            self.face_status.update()
            threading.Thread(
                target=self.voice.speak,
                args=("Face registration failed. Please try again.",)
            ).start()
            messagebox.showerror("Error", "Face registration failed")
            print("[DEBUG] register_face: Registration failed, face_id is None")

    def complete_registration(self, biometric_data):
        """Complete the registration process with biometric data"""
        if not biometric_data:
            messagebox.showerror("Error", "Biometric registration failed")
            print("[DEBUG] complete_registration: biometric_data is None or empty")
            return
        try:
            # Register user with biometric data
            user_id = self.db.register_user(
                name=self.temp_registration['name'],
                phone=self.temp_registration['phone'],
                pin=self.temp_registration['pin'],
                fingerprint_id=biometric_data.get('fingerprint_id'),
                face_id=biometric_data.get('face_id'),
                initial_balance=self.temp_registration['initial_balance']
            )
            print(f"[DEBUG] complete_registration: Registered user_id={user_id}, face_id={biometric_data.get('face_id')}")
            messagebox.showinfo(
                "Success",
                f"Registration successful!\nYour face ID: {biometric_data.get('face_id')}\nWelcome, {self.temp_registration['name']}!\nYour User ID is: {user_id}"
            )
            # Send welcome OTP
            self.generate_and_send_otp({'phone': self.temp_registration['phone']})
            # Clear temporary data
            self.temp_registration = None
            # Return to welcome screen
            self.show_welcome_screen()
        except ValueError as e:
            messagebox.showerror("Registration Failed", str(e))
            print(f"[DEBUG] complete_registration: ValueError: {e}")

    def show_otp_verification(self, user, otp):
        """Display OTP verification screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text="OTP Verification",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        # OTP frame
        otp_frame = ttk.Frame(self.main_container)
        otp_frame.pack(pady=20)
        
        ttk.Label(
            otp_frame,
            text="Enter the OTP sent to your phone:"
        ).pack(pady=10)
        
        otp_var = tk.StringVar()
        otp_entry = ttk.Entry(otp_frame, textvariable=otp_var)
        otp_entry.pack(pady=10)
        
        def verify_otp():
            if otp_var.get().strip() == otp:
                self.current_user = user
                self.db.update_last_login(user['id'])
                self.show_transaction_screen()
            else:
                messagebox.showerror("Error", "Invalid OTP")
                self.db.log_failed_login(user['id'])
        
        ttk.Button(
            otp_frame,
            text="Verify OTP",
            command=verify_otp,
            style='primary.TButton',
            width=20
        ).pack(pady=10)
        
        ttk.Button(
            otp_frame,
            text="Cancel",
            command=self.show_login_screen,
            style='secondary.TButton',
            width=20
        ).pack(pady=10)

    def show_transaction_screen(self):
        """Display transaction screen"""
        self.clear_container()
        
        ttk.Label(
            self.main_container,
            text=f"Welcome, {self.current_user['name']}",
            font=("Arial", 20, "bold")
        ).pack(pady=10)
        
        ttk.Label(
            self.main_container,
            text=f"Balance: ${self.current_user['balance']:.2f}",
            font=("Arial", 16)
        ).pack(pady=10)
        
        # Transactions frame
        trans_frame = ttk.Frame(self.main_container)
        trans_frame.pack(pady=20)
        
        def handle_withdraw():
            try:
                amount = float(withdraw_var.get().strip())
                if amount <= 0:
                    messagebox.showerror("Error", "Please enter a valid amount")
                    return
                
                if amount > self.current_user['balance']:
                    messagebox.showerror("Error", "Insufficient funds")
                    return
                
                # Update balance
                new_balance = self.db.update_balance(
                    self.current_user['id'],
                    amount,
                    'withdraw'
                )
                
                self.current_user['balance'] = new_balance
                messagebox.showinfo(
                    "Success",
                    f"Withdrawal successful!\nNew balance: ${new_balance:.2f}"
                )
                
                # Refresh screen
                self.show_transaction_screen()
                
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
        
        # Withdraw frame
        withdraw_frame = ttk.LabelFrame(trans_frame, text="Withdraw Money", padding=10)
        withdraw_frame.pack(pady=10, fill=X)
        
        withdraw_var = tk.StringVar()
        ttk.Entry(
            withdraw_frame,
            textvariable=withdraw_var
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            withdraw_frame,
            text="Withdraw",
            command=handle_withdraw,
            style='primary.TButton'
        ).pack(side=LEFT, padx=5)
        
        # Transaction history
        history_frame = ttk.LabelFrame(trans_frame, text="Recent Transactions", padding=10)
        history_frame.pack(pady=10, fill=BOTH)
        
        transactions = self.db.get_transaction_history(self.current_user['id'])
        for trans in transactions[:5]:  # Show last 5 transactions
            type_, amount, balance, timestamp = trans
            ttk.Label(
                history_frame,
                text=f"{timestamp}: {type_.title()} ${amount:.2f} - Balance: ${balance:.2f}"
            ).pack(pady=2)
        
        # Logout button
        ttk.Button(
            self.main_container,
            text="Logout",
            command=self.show_welcome_screen,
            style='danger.TButton',
            width=20
        ).pack(pady=20)

    def generate_and_send_otp(self, user):
        """Generate and send OTP to user's phone"""
        try:
            otp = str(random.randint(100000, 999999))
            message = self.twilio_client.messages.create(
                body=f'Your ATM OTP is: {otp}',
                from_=os.getenv('TWILIO_PHONE_NUMBER'),
                to=user['phone']
            )
            return otp
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send OTP: {str(e)}")
            return None

    def run(self):
        """Start the GUI application"""
        self.window.mainloop()

if __name__ == "__main__":
    # Create and run the ATM GUI
    atm = ATMGUI()
    atm.run()
