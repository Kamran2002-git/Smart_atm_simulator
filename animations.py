import tkinter as tk
from tkinter import ttk
import math

class AnimationManager:
    @staticmethod
    def slide_in(widget, direction='right', duration=500, distance=300):
        """Slide in animation for widgets
        direction: 'right', 'left', 'up', 'down'
        duration: in milliseconds
        distance: pixels to slide
        """
        if direction == 'right':
            start_x = -distance
            start_y = 0
            end_x = 0
            end_y = 0
        elif direction == 'left':
            start_x = distance
            start_y = 0
            end_x = 0
            end_y = 0
        elif direction == 'up':
            start_x = 0
            start_y = distance
            end_x = 0
            end_y = 0
        else:  # down
            start_x = 0
            start_y = -distance
            end_x = 0
            end_y = 0

        # Store original position
        widget.place(relx=0.5, rely=0.5, anchor='center')
        orig_x = widget.winfo_x()
        orig_y = widget.winfo_y()

        # Set initial position
        widget.place(x=orig_x + start_x, y=orig_y + start_y)
        
        steps = 30
        step_time = duration / steps
        
        def animate(step=0):
            if step < steps:
                progress = step / steps
                # Ease out cubic function
                t = 1 - (1 - progress) ** 3
                
                current_x = orig_x + start_x + (end_x - start_x) * t
                current_y = orig_y + start_y + (end_y - start_y) * t
                
                widget.place(x=current_x, y=current_y)
                widget.after(int(step_time), lambda: animate(step + 1))
            else:
                widget.place(x=orig_x + end_x, y=orig_y + end_y)
        
        animate()

    @staticmethod
    def fade_in(widget, duration=500):
        """Fade in animation for widgets"""
        widget.attributes('-alpha', 0.0)
        
        steps = 30
        step_time = duration / steps
        
        def animate(step=0):
            if step < steps:
                progress = step / steps
                # Ease out cubic
                alpha = 1 - (1 - progress) ** 3
                widget.attributes('-alpha', alpha)
                widget.after(int(step_time), lambda: animate(step + 1))
            else:
                widget.attributes('-alpha', 1.0)
        
        animate()

    @staticmethod
    def number_count(label, start, end, duration=1000, prefix='$', decimals=2):
        """Animate counting up/down a number"""
        steps = 30
        step_time = duration / steps
        
        def animate(step=0):
            if step < steps:
                progress = step / steps
                # Ease out cubic
                t = 1 - (1 - progress) ** 3
                
                current = start + (end - start) * t
                label.config(text=f"{prefix}{current:,.{decimals}f}")
                label.after(int(step_time), lambda: animate(step + 1))
            else:
                label.config(text=f"{prefix}{end:,.{decimals}f}")
        
        animate()

    @staticmethod
    def progress_bar(progressbar, start, end, duration=1000):
        """Animate progress bar"""
        steps = 30
        step_time = duration / steps
        
        def animate(step=0):
            if step < steps:
                progress = step / steps
                # Ease out cubic
                t = 1 - (1 - progress) ** 3
                
                current = start + (end - start) * t
                progressbar['value'] = current
                progressbar.after(int(step_time), lambda: animate(step + 1))
            else:
                progressbar['value'] = end
        
        animate()

    @staticmethod
    def button_pulse(button, duration=1000):
        """Create a pulsing effect on a button"""
        steps = 30
        step_time = duration / steps
        original_color = button.cget('bg')
        
        def animate(step=0):
            if step < steps:
                progress = step / steps
                # Sine wave for smooth pulsing
                factor = (math.sin(progress * math.pi * 2) + 1) / 2
                
                # Interpolate between original color and highlight
                r = int(factor * 255)
                g = int(factor * 255)
                b = int(factor * 255)
                
                color = f'#{r:02x}{g:02x}{b:02x}'
                button.configure(bg=color)
                button.after(int(step_time), lambda: animate(step + 1))
            else:
                button.configure(bg=original_color)
        
        animate()

    @staticmethod
    def shake(widget, amplitude=10, duration=500):
        """Shake animation for error feedback"""
        steps = 20
        step_time = duration / steps
        
        orig_x = widget.winfo_x()
        
        def animate(step=0):
            if step < steps:
                angle = step * math.pi * 2 / steps
                offset = amplitude * math.sin(angle) * (1 - step/steps)
                widget.place(x=orig_x + offset)
                widget.after(int(step_time), lambda: animate(step + 1))
            else:
                widget.place(x=orig_x)
        
        animate()

class LoadingScreen(tk.Toplevel):
    def __init__(self, parent, message="Processing...", duration=None):
        super().__init__(parent)
        self.title("")
        self.overrideredirect(True)
        
        # Center on parent
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        width = 300
        height = 100
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Semi-transparent background
        self.configure(bg='black')
        self.attributes('-alpha', 0.9)
        
        # Loading message
        self.message = ttk.Label(
            self,
            text=message,
            font=('Helvetica', 12),
            foreground='white',
            background='black'
        )
        self.message.pack(pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self,
            mode='indeterminate',
            length=200
        )
        self.progress.pack(pady=10)
        self.progress.start(10)
        
        if duration:
            self.after(duration, self.destroy)
    
    def update_message(self, message):
        """Update the loading message"""
        self.message.config(text=message)

class TransactionAnimation(tk.Toplevel):
    def __init__(self, parent, amount, transaction_type="withdraw"):
        super().__init__(parent)
        self.title("")
        self.overrideredirect(True)
        
        # Center on parent
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        width = 400
        height = 300
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # Semi-transparent dark background
        self.configure(bg='#1a1a1a')
        self.attributes('-alpha', 0.95)
        
        # Transaction icon (emoji)
        icon = "💸" if transaction_type == "withdraw" else "💰"
        icon_label = ttk.Label(
            self,
            text=icon,
            font=('Helvetica', 48),
            foreground='white',
            background='#1a1a1a'
        )
        icon_label.pack(pady=20)
        
        # Amount label
        self.amount_label = ttk.Label(
            self,
            text="$0.00",
            font=('Helvetica', 24, 'bold'),
            foreground='white',
            background='#1a1a1a'
        )
        self.amount_label.pack(pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self,
            mode='determinate',
            length=300
        )
        self.progress.pack(pady=20)
        
        # Start animations
        self.after(100, lambda: self.animate_transaction(amount))
    
    def animate_transaction(self, amount):
        """Animate the transaction amount and progress"""
        AnimationManager.number_count(
            self.amount_label,
            0,
            amount,
            duration=2000
        )
        
        AnimationManager.progress_bar(
            self.progress,
            0,
            100,
            duration=2000
        )
        
        # Close after animation
        self.after(2500, self.destroy)
