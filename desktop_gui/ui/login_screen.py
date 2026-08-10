"""
Login screen for the desktop GUI.
Cyber-minimalist design with neon accents.
"""

import sys
import os
import webbrowser
import customtkinter as ctk
from PIL import Image, ImageOps
from typing import Callable, Optional
from shared.logger import get_logger

logger = get_logger(__name__)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class LoginScreen(ctk.CTkFrame):
    """Login screen with cyber-minimalist design."""
    
    def __init__(self, parent, auth_manager, theme_manager, on_login_success: Callable):
        """
        Initialize login screen.
        
        Args:
            parent: Parent widget
            auth_manager: Authentication manager
            theme_manager: Theme manager for dynamic theming
            on_login_success: Callback on successful login
        """
        super().__init__(parent)
        self.auth_manager = auth_manager
        self.theme_manager = theme_manager
        self.on_login_success = on_login_success
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the login UI."""
        # Configure frame
        self.configure(fg_color="#0F1115")
        
        # Center container
        container = ctk.CTkFrame(
            self,
            fg_color="#1B1E24",
            corner_radius=16,
            border_width=1,
            border_color="#2C303B"
        )
        container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.65)
        
        # Logo - Factory icon (inverted for dark mode)
        try:
            logo_path = resource_path("assets/images/factory.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                logo_img = logo_img.resize((80, 80), Image.Resampling.LANCZOS)
                # Invert for dark mode (black to white)
                if logo_img.mode == 'RGBA':
                    r, g, b, a = logo_img.split()
                    rgb = Image.merge('RGB', (r, g, b))
                    inverted_rgb = ImageOps.invert(rgb)
                    logo_img = Image.merge('RGBA', inverted_rgb.split() + (a,))
                else:
                    logo_img = ImageOps.invert(logo_img)
                logo_photo = ctk.CTkImage(logo_img, size=(80, 80))
                title_label = ctk.CTkLabel(container, image=logo_photo, text="")
                title_label.pack(pady=(20, 10))
            else:
                # Fallback to emoji
                title_label = ctk.CTkLabel(container, text="🏭", font=("Roboto", 40))
                title_label.pack(pady=(20, 10))
        except Exception as e:
            logger.warning(f"Could not load factory logo: {e}")
            # Fallback to emoji
            title_label = ctk.CTkLabel(container, text="🏭", font=("Roboto", 40))
            title_label.pack(pady=(20, 10))
        
        # Title
        title_label = ctk.CTkLabel(
            container,
            text="INDUSTRY 4.0",
            font=("Roboto", 28, "bold"),
            text_color="#D0F235"
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ctk.CTkLabel(
            container,
            text="Predictive Maintenance System",
            font=("Roboto", 16),
            text_color="#8A909D"
        )
        subtitle_label.pack(pady=(0, 25))
        
        # Username field
        username_label = ctk.CTkLabel(
            container,
            text="Username",
            font=("Roboto", 12),
            text_color="#8A909D"
        )
        username_label.pack(pady=(20, 5))
        
        self.username_entry = ctk.CTkEntry(
            container,
            placeholder_text="Enter username",
            width=300,
            height=40,
            fg_color="#21252D",
            border_color="#2C303B",
            text_color="#FFFFFF",
            placeholder_text_color="#4A505A"
        )
        self.username_entry.pack(pady=5)
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        
        # Password field
        password_label = ctk.CTkLabel(
            container,
            text="Password",
            font=("Roboto", 12),
            text_color="#8A909D"
        )
        password_label.pack(pady=(15, 5))
        
        # Password frame to hold entry and button together
        password_frame = ctk.CTkFrame(container, fg_color="transparent")
        password_frame.pack(pady=5)
        
        # Password entry (exact same design as username field, same width)
        self.password_entry = ctk.CTkEntry(
            password_frame,
            placeholder_text="Enter password",
            width=300,
            height=40,
            fg_color="#21252D",
            border_color="#2C303B",
            text_color="#FFFFFF",
            placeholder_text_color="#4A505A",
            show="•"
        )
        self.password_entry.pack(side="left")
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        # Password visibility toggle button (positioned to appear inside, not covering border)
        self.password_visible = False
        self.toggle_password_btn = ctk.CTkButton(
            password_frame,
            text="👁️",
            width=20,
            height=20,
            fg_color="#21252D",
            hover_color="#2C303B",
            text_color="#8A909D",
            font=("Roboto", 12),
            corner_radius=0,
            anchor="center",
            command=self._toggle_password_visibility
        )
        self.toggle_password_btn.place(relx=0.93, rely=0.5, anchor="center")
        
        # Login button
        self.login_button = ctk.CTkButton(
            container,
            text="LOGIN",
            width=300,
            height=45,
            fg_color="#D0F235",
            hover_color="#E0F345",
            text_color="#0F1115",
            font=("Roboto", 14, "bold"),
            corner_radius=8,
            command=self.login
        )
        self.login_button.pack(pady=(25, 15))
        
        # Error message label with text wrapping
        self.error_label = ctk.CTkLabel(
            container,
            text="",
            font=("Roboto", 12),
            text_color="#FF6B00",
            wraplength=280,  # Wrap text to prevent overflow
            justify="center"
        )
        self.error_label.pack(pady=8)
        
        # Loading indicator label
        self.loading_label = ctk.CTkLabel(
            container,
            text="",
            font=("Roboto", 11),
            text_color="#00FF88"
        )
        self.loading_label.pack(pady=3)
        
        # Footer with copyright (clickable, always visible)
        footer_label = ctk.CTkLabel(
            container,
            text="© 2026 AliesterEroan. All rights reserved.",
            font=("Roboto", 9),
            text_color="#cdd6f4" if self.theme_manager.is_dark_mode() else "#4c4f69",
            cursor="hand2"
        )
        footer_label.place(relx=0.5, rely=0.98, anchor="center")
        footer_label.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/AliesterEroan"))
        
        # Focus on username
        self.username_entry.focus()
        
        # Check database connection status and show loading if needed
        self._check_db_status()
    
    def _check_db_status(self):
        """Check database connection status and update loading indicator."""
        try:
            if hasattr(self.auth_manager, 'app_controller') and self.auth_manager.app_controller:
                if not getattr(self.auth_manager.app_controller, 'db_connected', True):
                    self.loading_label.configure(text="⏳ Initializing database server...")
                    # Schedule a check after 2 seconds
                    self.after(2000, self._check_db_status)
                else:
                    # Clear loading indicator and error message when connected
                    self.loading_label.configure(text="")
                    self.error_label.configure(text="")
        except Exception as e:
            logger.error(f"Error checking DB status: {e}")
            self.loading_label.configure(text="")
    
    def login(self):
        """Attempt to login with provided credentials."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            self.show_error("Please enter username and password")
            return
        
        self.login_button.configure(state="disabled", text="LOGGING IN...")
        self.error_label.configure(text="")
        
        # Attempt authentication
        success, message, user_data = self.auth_manager.authenticate(username, password)
        
        if success:
            logger.info(f"Login successful: {username}")
            self.on_login_success(user_data)
        else:
            self.show_error(message)
            self.login_button.configure(state="normal", text="LOGIN")
    
    def show_error(self, message: str):
        """Show error message with clean formatting."""
        # Format long error messages into clean, human-readable text
        if "Database connection unavailable" in message:
            formatted_message = "🔴 Unable to connect to MySQL database server"
        elif "Invalid username or password" in message:
            formatted_message = "🔴 Invalid username or password"
        elif "Account is temporarily locked" in message:
            formatted_message = "🔴 Account is temporarily locked. Please try again later."
        elif "MySQL server" in message:
            formatted_message = "🔴 Database server is not responding"
        else:
            formatted_message = f"🔴 {message}"
        
        self.error_label.configure(text=formatted_message)
    
    def _toggle_password_visibility(self):
        """Toggle password visibility between hidden and shown."""
        self.password_visible = not self.password_visible
        
        if self.password_visible:
            self.password_entry.configure(show="")
            self.toggle_password_btn.configure(text="🙈")
        else:
            self.password_entry.configure(show="•")
            self.toggle_password_btn.configure(text="👁️")
        
        # Keep focus on password entry
        self.password_entry.focus()
