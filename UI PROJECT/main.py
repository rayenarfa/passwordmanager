#!/usr/bin/env python3
"""
UI PROJECT - Standalone UI-only demo for the Password Manager
This demo showcases the UI using Tkinter with in-memory data only.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# Local config (UI-only)
COLORS = {
    'bg_primary': '#f8f9fa',
    'bg_secondary': '#ffffff',
    'bg_dark': '#1a1d29',
    'accent_primary': '#6366f1',
    'accent_hover': '#4f46e5',
    'accent_secondary': '#10b981',
    'accent_secondary_hover': '#059669',
    'accent_warning': '#f59e0b',
    'accent_warning_hover': '#d97706',
    'accent_danger': '#ef4444',
    'accent_danger_hover': '#dc2626',
    'text_primary': '#1f2937',
    'text_secondary': '#6b7280',
    'text_light': '#9ca3af',
    'border': '#e5e7eb',
}

APP_TITLE = "🔒 Password Manager - UI Demo"
WINDOW_SIZE = "1100x700"


class ModernButton:
    def __init__(self, parent, text, command, bg_color, hover_color, fg="white", font=("Segoe UI", 10), **kwargs):
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.button = tk.Button(parent, text=text, command=command, bg=bg_color, fg=fg, font=font,
                                 relief=tk.FLAT, cursor="hand2", activebackground=hover_color,
                                 activeforeground=fg, **kwargs)
        self.button.bind("<Enter>", lambda e: self.button.config(bg=self.hover_color))
        self.button.bind("<Leave>", lambda e: self.button.config(bg=self.bg_color))
    def pack(self, **kwargs):
        self.button.pack(**kwargs)
    def grid(self, **kwargs):
        self.button.grid(**kwargs)


class UIDemoApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.configure(bg=COLORS['bg_primary'])

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('Treeview', background=COLORS['bg_secondary'], foreground=COLORS['text_primary'],
                             fieldbackground=COLORS['bg_secondary'], borderwidth=0, font=('Segoe UI', 10))
        self.style.configure('Treeview.Heading', background=COLORS['bg_primary'], foreground=COLORS['text_primary'],
                             font=('Segoe UI', 10, 'bold'), relief=tk.FLAT)
        self.style.map('Treeview', background=[('selected', COLORS['accent_primary'])], foreground=[('selected', 'white')])

        # In-memory demo state
        self.user_data = {"username": "demo_user", "passwords": [
            {"service": "Gmail", "username": "demo@gmail.com", "password": "••••••••"},
            {"service": "GitHub", "username": "demo", "password": "••••••••"},
            {"service": "Bank", "username": "demo_user", "password": "••••••••"},
        ]}

        self.search_var = tk.StringVar()
        self.password_tree = None

        self.show_startup_screen()

    # Startup UI
    def show_startup_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        main = tk.Frame(self.root, bg=COLORS['bg_primary'])
        main.pack(fill=tk.BOTH, expand=True)

        card = tk.Frame(main, bg=COLORS['bg_secondary'], padx=50, pady=50)
        card.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(card, text="🔒", font=("Segoe UI", 48), bg=COLORS['bg_secondary'], fg=COLORS['accent_primary']).pack()
        tk.Label(card, text="Password Manager", font=("Segoe UI", 28, "bold"), bg=COLORS['bg_secondary'], fg=COLORS['text_primary']).pack(pady=(0, 5))
        tk.Label(card, text="Secure • Offline • Private", font=("Segoe UI", 12), bg=COLORS['bg_secondary'], fg=COLORS['text_secondary']).pack(pady=(0, 30))

        tk.Label(card, text="Master Password", font=("Segoe UI", 11, "bold"), bg=COLORS['bg_secondary'], fg=COLORS['text_primary']).pack(fill=tk.X, pady=(0, 8))
        password_entry = tk.Entry(card, font=("Segoe UI", 11), show="•", bg="white", fg=COLORS['text_primary'], relief=tk.FLAT, bd=0,
                                  highlightthickness=1, highlightbackground=COLORS['border'], highlightcolor=COLORS['accent_primary'])
        password_entry.pack(fill=tk.X)
        password_entry.bind("<Return>", lambda e: self.show_main_screen())

        buttons = tk.Frame(card, bg=COLORS['bg_secondary'])
        buttons.pack(fill=tk.X, pady=(20, 0))
        ModernButton(buttons, "🚀 Login (UI Only)", self.show_main_screen, COLORS['accent_primary'], COLORS['accent_hover'], font=("Segoe UI", 12, "bold"), padx=30, pady=14).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 8))
        ModernButton(buttons, "✨ Sign Up (UI Only)", self._demo_signup, COLORS['accent_warning'], COLORS['accent_warning_hover'], font=("Segoe UI", 12, "bold"), padx=30, pady=14).pack(side=tk.LEFT, expand=True, fill=tk.X)

        tk.Label(card, text="UI Demo: Buttons navigate without saving data", font=("Segoe UI", 10), bg=COLORS['bg_secondary'], fg=COLORS['text_secondary']).pack(pady=(12, 0))

    def _demo_signup(self):
        username = simpledialog.askstring("Sign Up", "Enter username:", parent=self.root)
        if username:
            self.user_data["username"] = username
            messagebox.showinfo("Demo", "Signed up (UI only)")
            self.show_main_screen()

    # Main UI
    def show_main_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        main_container = tk.Frame(self.root, bg=COLORS['bg_primary'])
        main_container.pack(fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(main_container, bg=COLORS['bg_dark'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_content = tk.Frame(header, bg=COLORS['bg_dark'])
        header_content.pack(fill=tk.BOTH, padx=25, pady=15)

        left = tk.Frame(header_content, bg=COLORS['bg_dark'])
        left.pack(side=tk.LEFT)
        tk.Label(left, text="👤", font=("Segoe UI", 20), bg=COLORS['bg_dark'], fg="white").pack(side=tk.LEFT, padx=(0, 10))
        user_info = tk.Frame(left, bg=COLORS['bg_dark'])
        user_info.pack(side=tk.LEFT)
        tk.Label(user_info, text=f"Welcome, {self.user_data['username']}", font=("Segoe UI", 16, "bold"), bg=COLORS['bg_dark'], fg="white").pack(anchor="w")
        tk.Label(user_info, text=f"{len(self.user_data.get('passwords', []))} passwords (UI demo)", font=("Segoe UI", 11), bg=COLORS['bg_dark'], fg="#9ca3af").pack(anchor="w")

        right = tk.Frame(header_content, bg=COLORS['bg_dark'])
        right.pack(side=tk.RIGHT)
        ModernButton(right, "🚪 Exit", self.root.destroy, COLORS['accent_danger'], COLORS['accent_danger_hover'], font=("Segoe UI", 11), padx=20, pady=10).pack()

        # Content
        content_area = tk.Frame(main_container, bg=COLORS['bg_primary'])
        content_area.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)

        toolbar = tk.Frame(content_area, bg=COLORS['bg_secondary'], padx=20, pady=15)
        toolbar.pack(fill=tk.X, pady=(0, 20))

        search_frame = tk.Frame(toolbar, bg=COLORS['bg_secondary'])
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))
        tk.Label(search_frame, text="🔍", font=("Segoe UI", 14), bg=COLORS['bg_secondary'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=(0, 10))
        self.search_var.trace('w', lambda *args: self.refresh_password_list())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 11), bg="white", fg=COLORS['text_primary'], relief=tk.FLAT, bd=0, highlightthickness=1, highlightbackground=COLORS['border'], highlightcolor=COLORS['accent_primary'])
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        search_entry.insert(0, "Search passwords...")
        search_entry.bind("<FocusIn>", lambda e: (search_entry.delete(0, tk.END) if search_entry.get()=="Search passwords..." else None))

        actions = tk.Frame(toolbar, bg=COLORS['bg_secondary'])
        actions.pack(side=tk.RIGHT)
        ModernButton(actions, "🎲 Generate", self._demo_generate, COLORS['accent_primary'], COLORS['accent_hover'], font=("Segoe UI", 11, "bold"), padx=18, pady=10).pack(side=tk.LEFT, padx=(0, 10))
        ModernButton(actions, "➕ Add Password", self._demo_add_password, COLORS['accent_secondary'], COLORS['accent_secondary_hover'], font=("Segoe UI", 11, "bold"), padx=18, pady=10).pack(side=tk.LEFT)

        list_card = tk.Frame(content_area, bg=COLORS['bg_secondary'])
        list_card.pack(fill=tk.BOTH, expand=True)

        tree_frame = tk.Frame(list_card, bg=COLORS['bg_secondary'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=(0, 1))

        columns = ("Service", "Username", "Password")
        self.password_tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings", height=20)
        self.password_tree.heading("#0", text="", anchor=tk.W)
        self.password_tree.heading("Service", text="", anchor=tk.W)
        self.password_tree.heading("Username", text="", anchor=tk.W)
        self.password_tree.heading("Password", text="", anchor=tk.W)
        self.password_tree.column("#0", width=50, minwidth=50, stretch=tk.NO)
        self.password_tree.column("Service", width=280, minwidth=200)
        self.password_tree.column("Username", width=280, minwidth=200)
        self.password_tree.column("Password", width=200, minwidth=150)
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.password_tree.yview)
        self.password_tree.configure(yscrollcommand=scrollbar.set)
        self.password_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Context menu
        menu = tk.Menu(self.root, tearoff=0, bg=COLORS['bg_secondary'], fg=COLORS['text_primary'], font=("Segoe UI", 10))
        menu.add_command(label="👁️ View Details", command=self._demo_view)
        menu.add_command(label="✏️ Edit", command=self._demo_edit)
        menu.add_command(label="📋 Copy Password", command=self._demo_copy)
        menu.add_separator()
        menu.add_command(label="🗑️ Delete", command=self._demo_delete, foreground=COLORS['accent_danger'])
        self.password_tree.bind("<Button-3>", lambda e: (menu.post(e.x_root, e.y_root) if self.password_tree.selection() else None))
        self.password_tree.bind("<Double-1>", lambda e: self._demo_view())

        self.refresh_password_list()

    def refresh_password_list(self):
        for item in self.password_tree.get_children():
            self.password_tree.delete(item)
        q = self.search_var.get().lower()
        if q == "search passwords...":
            q = ""
        for idx, pwd in enumerate(self.user_data.get("passwords", [])):
            if not q or q in pwd.get("service", "").lower() or q in pwd.get("username", "").lower():
                icon = "🌐" if any(k in pwd.get("service", "").lower() for k in ["http", "www"]) else "🔑"
                masked = pwd.get("password", "")
                self.password_tree.insert("", tk.END, text=icon, values=(pwd.get("service", ""), pwd.get("username", ""), masked), tags=(idx,))

    # Demo actions (no persistence)
    def _demo_generate(self):
        messagebox.showinfo("Demo", "This opens the password generator dialog (UI only)")

    def _demo_add_password(self):
        service = simpledialog.askstring("Add Password", "Service:", parent=self.root)
        username = simpledialog.askstring("Add Password", "Username:", parent=self.root)
        password = simpledialog.askstring("Add Password", "Password:", parent=self.root, show='•')
        if service and password:
            self.user_data.setdefault("passwords", []).append({"service": service, "username": username or "", "password": "••••••••"})
            self.refresh_password_list()

    def _demo_edit(self):
        sel = self.password_tree.selection()
        if not sel:
            return
        idx = int(self.password_tree.item(sel[0], "tags")[0])
        current = self.user_data["passwords"][idx]
        new_service = simpledialog.askstring("Edit", "Service:", initialvalue=current.get("service", ""), parent=self.root)
        new_username = simpledialog.askstring("Edit", "Username:", initialvalue=current.get("username", ""), parent=self.root)
        if new_service is not None:
            current["service"] = new_service
            current["username"] = new_username or ""
            self.refresh_password_list()

    def _demo_view(self):
        sel = self.password_tree.selection()
        if not sel:
            return
        idx = int(self.password_tree.item(sel[0], "tags")[0])
        item = self.user_data["passwords"][idx]
        messagebox.showinfo("Details", f"Service: {item.get('service','')}\nUsername: {item.get('username','')}\nPassword: (hidden)")

    def _demo_copy(self):
        sel = self.password_tree.selection()
        if not sel:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append("demo-copied")
        messagebox.showinfo("Copied", "Password copied (demo)")

    def _demo_delete(self):
        sel = self.password_tree.selection()
        if not sel:
            return
        if not messagebox.askyesno("Confirm", "Delete this entry? (UI only)"):
            return
        idx = int(self.password_tree.item(sel[0], "tags")[0])
        self.user_data["passwords"].pop(idx)
        self.refresh_password_list()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = UIDemoApp()
    app.run()
