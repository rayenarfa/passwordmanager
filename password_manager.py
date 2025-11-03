#!/usr/bin/env python3
"""
Password Manager - A secure, offline password management application
Main application file - Refactored and optimized
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import os

# Import modules
import config
import crypto
import password_utils
from ui.components import ModernButton
from ui.screens import StartupScreen
from ui.dialogs import PasswordDialog, PasswordViewDialog, PasswordGeneratorDialog


class PasswordManager:
    """Main Password Manager application"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(config.APP_TITLE)
        self.root.geometry(config.WINDOW_SIZE)
        self.root.configure(bg=config.COLORS['bg_primary'])
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._configure_styles()
        
        # Data storage
        self.data_file = None
        self.master_password = None
        self.is_authenticated = False
        self.user_data = None
        
        # UI components
        self.startup_screen = None
        self.search_var = None
        self.password_tree = None
        
        # Start with login/signup screen
        self.show_startup_screen()
    
    def _configure_styles(self):
        """Configure ttk styles"""
        self.style.configure('Treeview',
                            background=config.COLORS['bg_secondary'],
                            foreground=config.COLORS['text_primary'],
                            fieldbackground=config.COLORS['bg_secondary'],
                            borderwidth=0,
                            font=('Segoe UI', 10))
        self.style.configure('Treeview.Heading',
                           background=config.COLORS['bg_primary'],
                           foreground=config.COLORS['text_primary'],
                           font=('Segoe UI', 10, 'bold'),
                           relief=tk.FLAT)
        self.style.map('Treeview',
                      background=[('selected', config.COLORS['accent_primary'])],
                      foreground=[('selected', 'white')])
    
    def show_startup_screen(self):
        """Display initial login/signup screen"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.startup_screen = StartupScreen(
            self.root,
            on_create_new=self.create_new_file,
            on_browse=self.browse_existing_file,
            on_login=self.handle_login,
            on_signup=self.handle_signup
        )
    
    def create_new_file(self):
        """Open file dialog to create a new data file"""
        filename = filedialog.asksaveasfilename(
            title="Create New Password Manager Data File",
            defaultextension=".pwm",
            filetypes=[("Password Manager Files", "*.pwm"), ("All Files", "*.*")],
            initialfile="passwords.pwm"
        )
        if filename and self.startup_screen:
            self.startup_screen.file_path_var.set(filename)
    
    def browse_existing_file(self):
        """Open file dialog to select an existing data file"""
        filename = filedialog.askopenfilename(
            title="Open Existing Password Manager Data File",
            defaultextension=".pwm",
            filetypes=[("Password Manager Files", "*.pwm"), ("All Files", "*.*")]
        )
        if filename and self.startup_screen:
            self.startup_screen.file_path_var.set(filename)
    
    def handle_signup(self):
        """Handle user signup"""
        if not self.startup_screen:
            return
        
        file_path = self.startup_screen.get_file_path()
        master_password = self.startup_screen.get_master_password()
        
        if not file_path:
            messagebox.showerror("Error", "Please select a data file")
            return
        
        is_valid, error_msg = password_utils.validate_password(master_password)
        if not is_valid:
            messagebox.showerror("Error", error_msg)
            return
        
        if os.path.exists(file_path):
            if not messagebox.askyesno("File Exists", "This file already exists. Overwrite?"):
                return
        
        username = simpledialog.askstring("Sign Up", "Enter your username:", parent=self.root)
        if not username:
            return
        
        try:
            initial_data = {"username": username, "passwords": []}
            crypto.save_to_file(file_path, initial_data, master_password)
            
            self.data_file = file_path
            self.master_password = master_password
            self.is_authenticated = True
            self.user_data = initial_data
            
            messagebox.showinfo("Success", "Account created successfully!")
            self.show_main_screen()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create account: {str(e)}")
    
    def handle_login(self):
        """Handle user login"""
        if not self.startup_screen:
            return
        
        file_path = self.startup_screen.get_file_path()
        master_password = self.startup_screen.get_master_password()
        
        if not file_path:
            messagebox.showerror("Error", "Please select a data file")
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("Error", "File does not exist. Please sign up first.")
            return
        
        if not master_password:
            messagebox.showerror("Error", "Please enter master password")
            return
        
        try:
            data = crypto.load_from_file(file_path, master_password)
            
            if "username" not in data or "passwords" not in data:
                messagebox.showerror("Error", "Invalid data file or wrong password")
                return
            
            self.data_file = file_path
            self.master_password = master_password
            self.is_authenticated = True
            self.user_data = data
            
            messagebox.showinfo("Success", f"Welcome back, {data['username']}!")
            self.show_main_screen()
        except Exception as e:
            messagebox.showerror("Error", "Invalid password or corrupted file")
    
    def show_main_screen(self):
        """Display main password management screen"""
        if not self.user_data:
            self.load_data()
        
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = tk.Frame(self.root, bg=config.COLORS['bg_primary'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self._build_header(main_container)
        
        # Content area
        content_area = tk.Frame(main_container, bg=config.COLORS['bg_primary'])
        content_area.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        # Toolbar
        self._build_toolbar(content_area)
        
        # Password list
        self._build_password_list(content_area)
        
        self.refresh_password_list()
    
    def _build_header(self, parent):
        """Build header bar"""
        header = tk.Frame(parent, bg=config.COLORS['bg_dark'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=config.COLORS['bg_dark'])
        header_content.pack(fill=tk.BOTH, padx=25, pady=15)
        
        # Left side - User info
        left_header = tk.Frame(header_content, bg=config.COLORS['bg_dark'])
        left_header.pack(side=tk.LEFT)
        
        tk.Label(left_header, text="👤", font=("Segoe UI", 20),
                bg=config.COLORS['bg_dark'], fg="white").pack(side=tk.LEFT, padx=(0, 10))
        
        user_info = tk.Frame(left_header, bg=config.COLORS['bg_dark'])
        user_info.pack(side=tk.LEFT)
        
        tk.Label(user_info, text=f"Welcome back, {self.user_data['username']}",
                font=("Segoe UI", 16, "bold"), bg=config.COLORS['bg_dark'],
                fg="white").pack(anchor="w")
        
        tk.Label(user_info, text=f"{len(self.user_data.get('passwords', []))} passwords saved",
                font=("Segoe UI", 11), bg=config.COLORS['bg_dark'],
                fg="#9ca3af").pack(anchor="w")
        
        # Right side - Logout
        right_header = tk.Frame(header_content, bg=config.COLORS['bg_dark'])
        right_header.pack(side=tk.RIGHT)
        
        ModernButton(right_header, "🚪 Logout", self.logout,
                    config.COLORS['accent_danger'], config.COLORS['accent_danger_hover'],
                    font=("Segoe UI", 11), padx=20, pady=10).pack()
    
    def _build_toolbar(self, parent):
        """Build toolbar with search and action buttons"""
        toolbar = tk.Frame(parent, bg=config.COLORS['bg_secondary'],
                          relief=tk.FLAT, padx=20, pady=15)
        toolbar.pack(fill=tk.X, pady=(0, 20))
        
        # Search
        search_frame = tk.Frame(toolbar, bg=config.COLORS['bg_secondary'])
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))
        
        tk.Label(search_frame, text="🔍", font=("Segoe UI", 14),
                bg=config.COLORS['bg_secondary'], fg=config.COLORS['text_secondary']).pack(
                side=tk.LEFT, padx=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_passwords())
        
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                               font=("Segoe UI", 11), bg="white",
                               fg=config.COLORS['text_primary'], relief=tk.FLAT, bd=0,
                               highlightthickness=1, highlightbackground=config.COLORS['border'],
                               highlightcolor=config.COLORS['accent_primary'],
                               insertbackground=config.COLORS['text_primary'])
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        search_entry.insert(0, "Search passwords...")
        search_entry.config(fg=config.COLORS['text_light'])
        
        def on_search_focus_in(event):
            if search_entry.get() == "Search passwords...":
                search_entry.delete(0, tk.END)
                search_entry.config(fg=config.COLORS['text_primary'])
        
        def on_search_focus_out(event):
            if not search_entry.get():
                search_entry.insert(0, "Search passwords...")
                search_entry.config(fg=config.COLORS['text_light'])
        
        search_entry.bind("<FocusIn>", on_search_focus_in)
        search_entry.bind("<FocusOut>", on_search_focus_out)
        
        # Action buttons
        action_buttons = tk.Frame(toolbar, bg=config.COLORS['bg_secondary'])
        action_buttons.pack(side=tk.RIGHT)
        
        ModernButton(action_buttons, "🎲 Generate", self.generate_password_dialog,
                    config.COLORS['accent_primary'], config.COLORS['accent_hover'],
                    font=("Segoe UI", 11, "bold"), padx=18, pady=10).pack(side=tk.LEFT, padx=(0, 10))
        
        ModernButton(action_buttons, "➕ Add Password", self.add_password,
                    config.COLORS['accent_secondary'], config.COLORS['accent_secondary_hover'],
                    font=("Segoe UI", 11, "bold"), padx=18, pady=10).pack(side=tk.LEFT)
    
    def _build_password_list(self, parent):
        """Build password list display"""
        list_card = tk.Frame(parent, bg=config.COLORS['bg_secondary'], relief=tk.FLAT)
        list_card.pack(fill=tk.BOTH, expand=True)
        
        # List header
        list_header = tk.Frame(list_card, bg=config.COLORS['bg_primary'], height=50)
        list_header.pack(fill=tk.X)
        list_header.pack_propagate(False)
        
        list_header_content = tk.Frame(list_header, bg=config.COLORS['bg_primary'])
        list_header_content.pack(fill=tk.BOTH, padx=20, pady=12)
        
        tk.Label(list_header_content, text="Service/Website",
                font=("Segoe UI", 11, "bold"), bg=config.COLORS['bg_primary'],
                fg=config.COLORS['text_primary']).pack(side=tk.LEFT)
        
        tk.Label(list_header_content, text="Username/Email",
                font=("Segoe UI", 11, "bold"), bg=config.COLORS['bg_primary'],
                fg=config.COLORS['text_primary']).place(relx=0.35, rely=0.5, anchor=tk.CENTER)
        
        # Treeview
        tree_frame = tk.Frame(list_card, bg=config.COLORS['bg_secondary'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=(0, 1))
        
        columns = ("Service", "Username", "Password")
        self.password_tree = ttk.Treeview(tree_frame, columns=columns,
                                         show="tree headings", height=20)
        
        self.password_tree.heading("#0", text="", anchor=tk.W)
        self.password_tree.heading("Service", text="", anchor=tk.W)
        self.password_tree.heading("Username", text="", anchor=tk.W)
        self.password_tree.heading("Password", text="", anchor=tk.W)
        
        self.password_tree.column("#0", width=50, minwidth=50, stretch=tk.NO)
        self.password_tree.column("Service", width=280, minwidth=200)
        self.password_tree.column("Username", width=280, minwidth=200)
        self.password_tree.column("Password", width=200, minwidth=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL,
                                 command=self.password_tree.yview)
        self.password_tree.configure(yscrollcommand=scrollbar.set)
        
        self.password_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Context menu
        context_menu = tk.Menu(self.root, tearoff=0,
                              bg=config.COLORS['bg_secondary'],
                              fg=config.COLORS['text_primary'],
                              font=("Segoe UI", 10))
        context_menu.add_command(label="👁️ View Details", command=self.view_password,
                               font=("Segoe UI", 10))
        context_menu.add_command(label="✏️ Edit", command=self.edit_password,
                               font=("Segoe UI", 10))
        context_menu.add_command(label="📋 Copy Password", command=self.copy_password,
                               font=("Segoe UI", 10))
        context_menu.add_separator()
        context_menu.add_command(label="🗑️ Delete", command=self.delete_password,
                               font=("Segoe UI", 10),
                               foreground=config.COLORS['accent_danger'])
        
        def show_context_menu(event):
            item = self.password_tree.selection()[0] if self.password_tree.selection() else None
            if item:
                context_menu.post(event.x_root, event.y_root)
        
        self.password_tree.bind("<Button-3>", show_context_menu)
        self.password_tree.bind("<Double-1>", lambda e: self.view_password())
    
    def filter_passwords(self):
        """Filter passwords based on search"""
        if not self.search_var:
            return
        
        search_term = self.search_var.get().lower()
        if search_term == "search passwords...":
            search_term = ""
        
        for item in self.password_tree.get_children():
            self.password_tree.delete(item)
        
        passwords = self.user_data.get("passwords", [])
        for idx, pwd_entry in enumerate(passwords):
            service = pwd_entry.get("service", "").lower()
            username = pwd_entry.get("username", "").lower()
            
            if not search_term or search_term in service or search_term in username:
                masked_pwd = "•" * min(len(pwd_entry.get("password", "")), 20)
                icon = "🌐" if "http" in service or "www" in service else "🔑"
                self.password_tree.insert("", tk.END, text=icon,
                                         values=(pwd_entry.get("service", ""),
                                                pwd_entry.get("username", ""),
                                                masked_pwd),
                                         tags=(idx,))
    
    def refresh_password_list(self):
        """Refresh the password list display"""
        if not self.password_tree:
            return
        
        for item in self.password_tree.get_children():
            self.password_tree.delete(item)
        
        self.filter_passwords()
    
    def load_data(self):
        """Load encrypted data from file"""
        try:
            self.user_data = crypto.load_from_file(self.data_file, self.master_password)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            self.logout()
    
    def save_data(self):
        """Save encrypted data to file"""
        try:
            existing_salt = crypto.get_salt_from_file(self.data_file)
            crypto.save_to_file(self.data_file, self.user_data, self.master_password, existing_salt)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")
    
    def add_password(self):
        """Add a new password entry"""
        def on_save(service, username, password):
            if "passwords" not in self.user_data:
                self.user_data["passwords"] = []
            
            self.user_data["passwords"].append({
                "service": service,
                "username": username,
                "password": password
            })
            
            self.save_data()
            self.refresh_password_list()
            messagebox.showinfo("Success", "Password saved successfully!")
        
        PasswordDialog(self.root, "➕ Add New Password",
                      config.COLORS['accent_secondary'], on_save)
    
    def view_password(self):
        """View password details"""
        selection = self.password_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a password entry")
            return
        
        item = selection[0]
        tags = self.password_tree.item(item, "tags")
        if not tags:
            return
        
        idx = int(tags[0])
        pwd_entry = self.user_data["passwords"][idx]
        PasswordViewDialog(self.root, pwd_entry)
    
    def edit_password(self):
        """Edit password entry"""
        selection = self.password_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a password entry")
            return
        
        item = selection[0]
        tags = self.password_tree.item(item, "tags")
        if not tags:
            return
        
        idx = int(tags[0])
        pwd_entry = self.user_data["passwords"][idx]
        
        def on_save(service, username, password):
            self.user_data["passwords"][idx] = {
                "service": service,
                "username": username,
                "password": password
            }
            
            self.save_data()
            self.refresh_password_list()
            messagebox.showinfo("Success", "Password updated successfully!")
        
        PasswordDialog(self.root, "✏️ Edit Password",
                      config.COLORS['accent_warning'], on_save, pwd_entry)
    
    def delete_password(self):
        """Delete password entry"""
        selection = self.password_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a password entry")
            return
        
        if not messagebox.askyesno("Confirm Delete",
                                  "Are you sure you want to delete this password entry?"):
            return
        
        item = selection[0]
        tags = self.password_tree.item(item, "tags")
        if not tags:
            return
        
        idx = int(tags[0])
        self.user_data["passwords"].pop(idx)
        self.save_data()
        self.refresh_password_list()
        messagebox.showinfo("Success", "Password entry deleted")
    
    def copy_password(self):
        """Copy password to clipboard"""
        selection = self.password_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a password entry")
            return
        
        item = selection[0]
        tags = self.password_tree.item(item, "tags")
        if not tags:
            return
        
        idx = int(tags[0])
        password = self.user_data["passwords"][idx].get("password", "")
        
        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        messagebox.showinfo("Copied", "Password copied to clipboard!")
    
    def generate_password_dialog(self):
        """Show password generator dialog"""
        PasswordGeneratorDialog(self.root)
    
    def logout(self):
        """Logout and return to login screen"""
        self.is_authenticated = False
        self.data_file = None
        self.master_password = None
        self.user_data = None
        self.show_startup_screen()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()


if __name__ == "__main__":
    app = PasswordManager()
    app.run()
