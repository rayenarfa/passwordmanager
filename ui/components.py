"""
UI Components - Reusable UI elements
"""

import tkinter as tk


class ModernButton:
    """Custom button class with hover effects"""
    
    def __init__(self, parent, text, command, bg_color, hover_color, fg="white", 
                 font=("Segoe UI", 10), **kwargs):
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.original_bg = bg_color
        
        self.button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg=fg,
            font=font,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground=hover_color,
            activeforeground=fg,
            **kwargs
        )
        
        # Bind hover events
        self.button.bind("<Enter>", self.on_enter)
        self.button.bind("<Leave>", self.on_leave)
    
    def on_enter(self, event):
        """Handle mouse enter event"""
        self.button.config(bg=self.hover_color)
    
    def on_leave(self, event):
        """Handle mouse leave event"""
        self.button.config(bg=self.original_bg)
    
    def pack(self, **kwargs):
        """Pack the button"""
        self.button.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Grid the button"""
        self.button.grid(**kwargs)
    
    def place(self, **kwargs):
        """Place the button"""
        self.button.place(**kwargs)
    
    def config(self, **kwargs):
        """Configure button"""
        self.button.config(**kwargs)
        if 'bg' in kwargs:
            self.original_bg = kwargs['bg']
            self.bg_color = kwargs['bg']



