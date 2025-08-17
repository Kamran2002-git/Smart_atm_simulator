import pyttsx3
import threading

class VoiceAssistant:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(VoiceAssistant, cls).__new__(cls)
                cls._instance.initialized = False
            return cls._instance
    
    def __init__(self):
        if not self.initialized:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)  # Speed of speech
                self.engine.setProperty('volume', 0.9)  # Volume level
                voices = self.engine.getProperty('voices')
                # Set a female voice if available
                for voice in voices:
                    if "female" in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                self.speaking = False
                self.initialized = True
            except Exception as e:
                print(f"Error initializing voice: {str(e)}")
                self.initialized = False
    
    def speak(self, text):
        """Speak the given text in a background thread"""
        if not self.initialized:
            print(f"Voice not initialized, text was: {text}")
            return
        
        if self.speaking:
            return
        
        def speak_thread():
            try:
                self.speaking = True
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"Error in speech: {str(e)}")
            finally:
                self.speaking = False
        
        thread = threading.Thread(target=speak_thread)
        thread.daemon = True
        thread.start()
            
    def stop(self):
        """Stop current speech"""
        self.engine.stop()
