"""
UI Screen components - Startup and main screens
"""

import tkinter as tk
from tkinter import ttk
import os
from ui.components import ModernButton
import config


class StartupScreen:
    """Startup/login screen UI"""
    
    def __init__(self, parent, on_create_new, on_browse, on_login, on_signup):
        self.parent = parent
        self.on_create_new = on_create_new
        self.on_browse = on_browse
        self.on_login = on_login
        self.on_signup = on_signup
        
        self.file_path_var = tk.StringVar()
        self.master_password_var = tk.StringVar()
        self.info_label = None
        
        self.build()
    
    def build(self):
        """Build the startup screen"""
        # Main container
        main_container = tk.Frame(self.parent, bg=config.COLORS['bg_primary'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Centered card container
        card_container = tk.Frame(main_container, bg=config.COLORS['bg_primary'])
        card_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Main card
        card = tk.Frame(card_container, bg=config.COLORS['bg_secondary'], 
                       relief=tk.FLAT, padx=50, pady=50)
        card.pack()
        
        # Logo/Title section
        logo_frame = tk.Frame(card, bg=config.COLORS['bg_secondary'])
        logo_frame.pack(pady=(0, 10))
        
        tk.Label(logo_frame, text="🔒", font=("Segoe UI", 48),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['accent_primary']).pack()
        
        tk.Label(card, text="Password Manager", font=("Segoe UI", 28, "bold"),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['text_primary']).pack(pady=(0, 5))
        
        tk.Label(card, text="Secure • Offline • Private", font=("Segoe UI", 12),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['text_secondary']).pack(pady=(0, 40))
        
        # File selection
        self._build_file_section(card)
        
        # Password section
        self._build_password_section(card)
        
        # Action buttons
        self._build_action_buttons(card)
        
        # Info label
        self._build_info_label(card)
        
        # Update info label when file path changes
        self.file_path_var.trace('w', self._update_info_label)
    
    def _build_file_section(self, parent):
        """Build file selection section"""
        file_section = tk.Frame(parent, bg=config.COLORS['bg_secondary'])
        file_section.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(file_section, text="Data File", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['text_primary'],
                anchor="w").pack(fill=tk.X, pady=(0, 8))
        
        file_input_frame = tk.Frame(file_section, bg=config.COLORS['bg_secondary'])
        file_input_frame.pack(fill=tk.X)
        
        file_entry = tk.Entry(file_input_frame, textvariable=self.file_path_var,
                             font=("Segoe UI", 11), bg="white", fg=config.COLORS['text_primary'],
                             relief=tk.FLAT, bd=0, highlightthickness=1,
                             highlightbackground=config.COLORS['border'],
                             highlightcolor=config.COLORS['accent_primary'],
                             insertbackground=config.COLORS['text_primary'])
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        
        file_button_frame = tk.Frame(file_input_frame, bg=config.COLORS['bg_secondary'])
        file_button_frame.pack(side=tk.LEFT)
        
        ModernButton(file_button_frame, "➕ Create New", self.on_create_new,
                    config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                    font=("Segoe UI", 10, "bold"), padx=18, pady=12).pack(side=tk.LEFT, padx=(0, 6))
        
        ModernButton(file_button_frame, "📂 Browse", self.on_browse,
                    config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                    font=("Segoe UI", 10, "bold"), padx=18, pady=12).pack(side=tk.LEFT)
    
    def _build_password_section(self, parent):
        """Build password input section"""
        password_section = tk.Frame(parent, bg=config.COLORS['bg_secondary'])
        password_section.pack(fill=tk.X, pady=(0, 30))
        
        tk.Label(password_section, text="Master Password", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['text_primary'],
                anchor="w").pack(fill=tk.X, pady=(0, 8))
        
        password_entry = tk.Entry(password_section, textvariable=self.master_password_var,
                                font=("Segoe UI", 11), show="•", bg="white",
                                fg=config.COLORS['text_primary'], relief=tk.FLAT, bd=0,
                                highlightthickness=1, highlightbackground=config.COLORS['border'],
                                highlightcolor=config.COLORS['accent_primary'],
                                insertbackground=config.COLORS['text_primary'])
        password_entry.pack(fill=tk.X)
        password_entry.bind("<Return>", lambda e: self.on_login())
    
    def _build_action_buttons(self, parent):
        """Build action buttons"""
        button_frame = tk.Frame(parent, bg=config.COLORS['bg_secondary'])
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        ModernButton(button_frame, "🚀 Login", self.on_login,
                    config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                    font=("Segoe UI", 12, "bold"), padx=30, pady=14).pack(
                    side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        
        ModernButton(button_frame, "✨ Sign Up", self.on_signup,
                    config.COLORS['accent_warning'], config.COLORS['accent_warning_hover'],
                    font=("Segoe UI", 12, "bold"), padx=30, pady=14).pack(
                    side=tk.LEFT, fill=tk.X, expand=True)
    
    def _build_info_label(self, parent):
        """Build info label"""
        self.info_label = tk.Label(parent,
                                  text="👤 First time? Click 'Create New' • Returning? Click 'Browse'",
                                  font=("Segoe UI", 10), bg=config.COLORS['bg_secondary'],
                                  fg=config.COLORS['text_secondary'], wraplength=400,
                                  justify=tk.CENTER)
        self.info_label.pack(pady=(10, 0))
    
    def _update_info_label(self, *args):
        """Update info label based on file selection"""
        file_path = self.file_path_var.get().strip()
        if file_path:
            if os.path.exists(file_path):
                self.info_label.config(
                    text=f"✅ File found: {os.path.basename(file_path)}\nEnter master password and click 'Login'",
                    fg=config.COLORS['accent_secondary'], font=("Segoe UI", 10, "bold"))
            else:
                self.info_label.config(
                    text=f"📝 New file: {os.path.basename(file_path)}\nEnter master password and click 'Sign Up'",
                    fg=config.COLORS['accent_warning'], font=("Segoe UI", 10, "bold"))
        else:
            self.info_label.config(
                text="👤 First time? Click 'Create New' • Returning? Click 'Browse'",
                fg=config.COLORS['text_secondary'], font=("Segoe UI", 10))
    
    def get_file_path(self):
        """Get selected file path"""
        return self.file_path_var.get().strip()
    
    def get_master_password(self):
        """Get master password"""
        return self.master_password_var.get()
    
    def clear_password(self):
        """Clear password field"""
        self.master_password_var.set("")
    
    def clear_file_path(self):
        """Clear file path"""
        self.file_path_var.set("")



