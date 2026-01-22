"""
Dialog components for password management
"""

import tkinter as tk
from tkinter import messagebox
from ui.components import ModernButton
from password_utils import generate_strong_password, calculate_password_strength
import config


class PasswordDialog:
    """Dialog for adding/editing passwords"""
    
    def __init__(self, parent, title, header_color, on_save, initial_data=None):
        self.parent = parent
        self.on_save = on_save
        self.initial_data = initial_data or {}
        self.strength_label = None
        self.password_entry = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x520")
        self.dialog.configure(bg=config.COLORS['bg_primary'])
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._center_dialog()
        self._build_ui(title, header_color)
    
    def _center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (520 // 2)
        self.dialog.geometry(f"500x520+{x}+{y}")
    
    def _build_ui(self, title, header_color):
        """Build dialog UI"""
        # Header
        header = tk.Frame(self.dialog, bg=header_color, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=header_color)
        header_content.pack(fill=tk.BOTH, padx=25, pady=15)
        
        tk.Label(header_content, text=title, font=("Segoe UI", 18, "bold"),
                bg=header_color, fg="white").pack(anchor="w")
        
        # Content
        self.content = tk.Frame(self.dialog, bg=config.COLORS['bg_primary'], padx=30, pady=25)
        self.content.pack(fill=tk.BOTH, expand=True)
        
        # Fields
        self.service_entry = self._create_field("Service/Website", 0, 
                                                self.initial_data.get("service", ""))
        self.username_entry = self._create_field("Username/Email", 2,
                                                 self.initial_data.get("username", ""))
        self.password_entry = self._create_password_field()
        # Store reference for _update_strength
        self._password_entry_ref = self.password_entry
        
        # Buttons
        self._build_buttons()
        
        self.service_entry.focus()
    
    def _create_field(self, label_text, row, initial_value=""):
        """Create a text field"""
        tk.Label(self.content, text=label_text, font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").grid(row=row, column=0, sticky="w", pady=(0, 8))
        
        entry = tk.Entry(self.content, font=("Segoe UI", 11), bg="white",
                        fg=config.COLORS['text_primary'], relief=tk.FLAT, bd=0,
                        highlightthickness=1, highlightbackground=config.COLORS['border'],
                        highlightcolor=config.COLORS['accent_primary'],
                        insertbackground=config.COLORS['text_primary'])
        entry.grid(row=row+1, column=0, sticky="ew", pady=(0, 20))
        
        if initial_value:
            entry.insert(0, initial_value)
        
        return entry
    
    def _create_password_field(self):
        """Create password field with strength indicator"""
        password_label_frame = tk.Frame(self.content, bg=config.COLORS['bg_primary'])
        password_label_frame.grid(row=4, column=0, sticky="w", pady=(0, 8))
        
        tk.Label(password_label_frame, text="Password", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").pack(side=tk.LEFT)
        
        self.strength_label = tk.Label(password_label_frame, text="", font=("Segoe UI", 9),
                                       bg=config.COLORS['bg_primary'], anchor="w")
        self.strength_label.pack(side=tk.LEFT, padx=(10, 0))
        
        password_entry = tk.Entry(self.content, font=("Segoe UI", 11), show="•",
                                 bg="white", fg=config.COLORS['text_primary'],
                                 relief=tk.FLAT, bd=0, highlightthickness=1,
                                 highlightbackground=config.COLORS['border'],
                                 highlightcolor=config.COLORS['accent_primary'],
                                 insertbackground=config.COLORS['text_primary'])
        password_entry.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        
        if self.initial_data.get("password"):
            password_entry.insert(0, self.initial_data.get("password", ""))
            if self.initial_data.get("password"):
                self._update_strength()
        
        password_entry.bind("<KeyRelease>", lambda e: self._update_strength())
        
        # Password length control
        length_frame = tk.Frame(self.content, bg=config.COLORS['bg_primary'])
        length_frame.grid(row=6, column=0, sticky="ew", pady=(0, 10))
        
        length_label_frame = tk.Frame(length_frame, bg=config.COLORS['bg_primary'])
        length_label_frame.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(length_label_frame, text="Password Length", font=("Segoe UI", 10),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_secondary'],
                anchor="w").pack(side=tk.LEFT)
        
        self.length_var = tk.IntVar(value=16)
        length_value_var = tk.StringVar(value="16")
        length_value_label = tk.Label(length_label_frame,
                                      textvariable=length_value_var,
                                      font=("Segoe UI", 10, "bold"),
                                      bg=config.COLORS['bg_primary'],
                                      fg=config.COLORS['accent_primary'])
        length_value_label.pack(side=tk.RIGHT)
        
        def update_length_label(val):
            length_value_var.set(str(int(float(val))))
        
        length_scale = tk.Scale(length_frame, from_=8, to=64, orient=tk.HORIZONTAL,
                               variable=self.length_var, command=update_length_label,
                               font=("Segoe UI", 9), bg=config.COLORS['bg_primary'],
                               fg=config.COLORS['text_primary'], highlightthickness=0,
                               activebackground=config.COLORS['accent_primary'],
                               troughcolor=config.COLORS['border'])
        length_scale.pack(fill=tk.X)
        
        # Controls
        controls = tk.Frame(self.content, bg=config.COLORS['bg_primary'])
        controls.grid(row=7, column=0, sticky="w", pady=(0, 20))
        
        def toggle_visibility():
            if password_entry.cget('show') == '•':
                password_entry.config(show='')
                toggle_btn.config(text="🙈 Hide")
            else:
                password_entry.config(show='•')
                toggle_btn.config(text="👁️ Show")
        
        toggle_btn = ModernButton(controls, "👁️ Show", toggle_visibility,
                                 config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                                 font=("Segoe UI", 10), padx=15, pady=8)
        toggle_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        def generate_and_fill():
            generated = generate_strong_password(self.length_var.get())
            password_entry.delete(0, tk.END)
            password_entry.insert(0, generated)
            password_entry.config(show='')
            toggle_btn.config(text="🙈 Hide")
            self._update_strength()
        
        ModernButton(controls, "🎲 Generate Strong", generate_and_fill,
                   config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                   font=("Segoe UI", 10), padx=15, pady=8).pack(side=tk.LEFT)
        
        self.content.columnconfigure(0, weight=1)
        return password_entry
    
    def _update_strength(self):
        """Update password strength indicator"""
        if not self._password_entry_ref:
            return
        pwd = self._password_entry_ref.get()
        if pwd and self.strength_label:
            strength, color = calculate_password_strength(pwd)
            self.strength_label.config(text=f"Strength: {strength}", fg=color)
        elif self.strength_label:
            self.strength_label.config(text="")
    
    def _build_buttons(self):
        """Build dialog buttons"""
        button_frame = tk.Frame(self.content, bg=config.COLORS['bg_primary'])
        button_frame.grid(row=8, column=0, sticky="ew", pady=(10, 0))
        
        ModernButton(button_frame, "Cancel", self.dialog.destroy,
                    config.COLORS['text_light'], config.COLORS['text_secondary'],
                    font=("Segoe UI", 11), padx=25, pady=12).pack(side=tk.LEFT, padx=(0, 10))
        
        def save():
            service = self.service_entry.get().strip()
            username = self.username_entry.get().strip()
            password = self.password_entry.get().strip()
            
            if not service or not password:
                messagebox.showerror("Error", "Service and Password are required")
                return
            
            self.on_save(service, username, password)
            self.dialog.destroy()
        
        ModernButton(button_frame, "💾 Save Password", save,
                    config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                    font=("Segoe UI", 11, "bold"), padx=25, pady=12).pack(side=tk.RIGHT)
    
    def get_values(self):
        """Get field values"""
        password = self._password_entry_ref.get().strip() if self._password_entry_ref else ""
        return {
            "service": self.service_entry.get().strip(),
            "username": self.username_entry.get().strip(),
            "password": password
        }


class PasswordViewDialog:
    """Dialog for viewing password details"""
    
    def __init__(self, parent, password_entry):
        self.parent = parent
        self.password_entry = password_entry
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Password Details")
        self.dialog.geometry("550x400")
        self.dialog.configure(bg=config.COLORS['bg_primary'])
        self.dialog.transient(parent)
        
        self._center_dialog()
        self._build_ui()
    
    def _center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (550 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (400 // 2)
        self.dialog.geometry(f"550x400+{x}+{y}")
    
    def _build_ui(self):
        """Build dialog UI"""
        # Header
        header = tk.Frame(self.dialog, bg=config.COLORS['accent_primary'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=config.COLORS['accent_primary'])
        header_content.pack(fill=tk.BOTH, padx=25, pady=15)
        
        tk.Label(header_content, text="🔍 Password Details", font=("Segoe UI", 18, "bold"),
                bg=config.COLORS['accent_primary'], fg="white").pack(anchor="w")
        
        # Content
        content = tk.Frame(self.dialog, bg=config.COLORS['bg_primary'], padx=30, pady=25)
        content.pack(fill=tk.BOTH, expand=True)
        
        self._create_detail_field(content, "Service/Website", 
                                 self.password_entry.get("service", ""), 0)
        self._create_detail_field(content, "Username/Email",
                                 self.password_entry.get("username", ""), 2, copyable=True)
        self._create_password_field(content, 4)
        
        ModernButton(content, "Close", self.dialog.destroy,
                    config.COLORS['text_secondary'], config.COLORS['text_primary'],
                    font=("Segoe UI", 11), padx=30, pady=12).grid(row=6, column=0, pady=(10, 0))
        
        content.columnconfigure(0, weight=1)
    
    def _create_detail_field(self, parent, label_text, value, row, copyable=False):
        """Create a detail field"""
        tk.Label(parent, text=label_text, font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").grid(row=row, column=0, sticky="w", pady=(0, 8))
        
        field_frame = tk.Frame(parent, bg=config.COLORS['bg_primary'])
        field_frame.grid(row=row+1, column=0, sticky="ew", pady=(0, 20))
        
        value_label = tk.Label(field_frame, text=value if value else "(empty)",
                              font=("Segoe UI", 12), bg="white", fg=config.COLORS['text_primary'],
                              anchor="w", padx=15, pady=12, relief=tk.FLAT, bd=0)
        value_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        if copyable:
            def copy_text():
                self.dialog.clipboard_clear()
                self.dialog.clipboard_append(value)
                messagebox.showinfo("Copied", "Copied to clipboard!")
            
            ModernButton(field_frame, "📋 Copy", copy_text,
                        config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                        font=("Segoe UI", 10), padx=15, pady=10).pack(side=tk.LEFT, padx=(10, 0))
    
    def _create_password_field(self, parent, row):
        """Create password field with copy"""
        tk.Label(parent, text="Password", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").grid(row=row, column=0, sticky="w", pady=(0, 8))
        
        password_frame = tk.Frame(parent, bg=config.COLORS['bg_primary'])
        password_frame.grid(row=row+1, column=0, sticky="ew", pady=(0, 20))
        
        password = self.password_entry.get("password", "")
        password_label = tk.Label(password_frame, text=password,
                                 font=("Courier", 13, "bold"), bg="white",
                                 fg=config.COLORS['accent_secondary'], anchor="w",
                                 padx=15, pady=12, relief=tk.FLAT, bd=0)
        password_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        def copy_password():
            self.dialog.clipboard_clear()
            self.dialog.clipboard_append(password)
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        
        ModernButton(password_frame, "📋 Copy", copy_password,
                    config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                    font=("Segoe UI", 10), padx=15, pady=10).pack(side=tk.LEFT, padx=(10, 0))


class PasswordGeneratorDialog:
    """Dialog for password generation"""
    
    def __init__(self, parent):
        self.parent = parent
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Generate Strong Password")
        self.dialog.geometry("500x350")
        self.dialog.configure(bg=config.COLORS['bg_primary'])
        self.dialog.transient(parent)
        
        self._center_dialog()
        self._build_ui()
    
    def _center_dialog(self):
        """Center dialog on screen"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (350 // 2)
        self.dialog.geometry(f"500x350+{x}+{y}")
    
    def _build_ui(self):
        """Build dialog UI"""
        # Header
        header = tk.Frame(self.dialog, bg=config.COLORS['accent_primary'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=config.COLORS['accent_primary'])
        header_content.pack(fill=tk.BOTH, padx=25, pady=15)
        
        tk.Label(header_content, text="🎲 Password Generator", font=("Segoe UI", 18, "bold"),
                bg=config.COLORS['accent_primary'], fg="white").pack(anchor="w")
        
        # Content
        content = tk.Frame(self.dialog, bg=config.COLORS['bg_primary'], padx=30, pady=25)
        content.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(content, text="Password Length", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").pack(fill=tk.X, pady=(0, 10))
        
        length_frame = tk.Frame(content, bg=config.COLORS['bg_primary'])
        length_frame.pack(fill=tk.X, pady=(0, 20))
        
        length_var = tk.IntVar(value=16)
        length_value_label = tk.Label(length_frame,
                                      textvariable=tk.StringVar(value="16"),
                                      font=("Segoe UI", 14, "bold"),
                                      bg=config.COLORS['bg_primary'],
                                      fg=config.COLORS['accent_primary'], width=4)
        length_value_label.pack(side=tk.RIGHT)
        
        def update_length_label(val):
            length_value_label.config(text=str(int(float(val))))
            regenerate()
        
        length_scale = tk.Scale(length_frame, from_=8, to=64, orient=tk.HORIZONTAL,
                               variable=length_var, command=update_length_label,
                               font=("Segoe UI", 10), bg=config.COLORS['bg_primary'],
                               fg=config.COLORS['text_primary'], highlightthickness=0,
                               activebackground=config.COLORS['accent_primary'],
                               troughcolor=config.COLORS['border'])
        length_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))
        
        tk.Label(content, text="Generated Password", font=("Segoe UI", 11, "bold"),
                bg=config.COLORS['bg_primary'], fg=config.COLORS['text_primary'],
                anchor="w").pack(fill=tk.X, pady=(0, 10))
        
        password_entry = tk.Entry(content, font=("Courier", 14, "bold"), bg="white",
                                 fg=config.COLORS['accent_secondary'], relief=tk.FLAT,
                                 bd=0, highlightthickness=1,
                                 highlightbackground=config.COLORS['border'],
                                 highlightcolor=config.COLORS['accent_primary'],
                                 insertbackground=config.COLORS['text_primary'],
                                 justify=tk.CENTER)
        password_entry.pack(fill=tk.X, pady=(0, 20))
        
        def regenerate():
            new_pwd = generate_strong_password(length_var.get())
            password_entry.delete(0, tk.END)
            password_entry.insert(0, new_pwd)
        
        generated_password = generate_strong_password(length_var.get())
        password_entry.insert(0, generated_password)
        
        button_frame = tk.Frame(content, bg=config.COLORS['bg_primary'])
        button_frame.pack(fill=tk.X)
        
        ModernButton(button_frame, "🔄 Regenerate", regenerate,
                    config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                    font=("Segoe UI", 11), padx=20, pady=12).pack(side=tk.LEFT, padx=(0, 10))
        
        def copy_password():
            self.dialog.clipboard_clear()
            self.dialog.clipboard_append(password_entry.get())
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        
        ModernButton(button_frame, "📋 Copy", copy_password,
                    config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                    font=("Segoe UI", 11), padx=20, pady=12).pack(side=tk.LEFT, padx=(0, 10))
        
        ModernButton(button_frame, "Close", self.dialog.destroy,
                    config.COLORS['text_secondary'], config.COLORS['text_primary'],
                    font=("Segoe UI", 11), padx=20, pady=12).pack(side=tk.RIGHT)

