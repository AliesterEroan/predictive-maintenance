"""
Main window for the desktop GUI.
Features sidebar navigation and page container.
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


class MainWindow(ctk.CTkFrame):
    """Main application window with sidebar navigation."""
    
    def __init__(self, parent, app_controller, theme_manager, settings_manager, 
                 auth_manager, on_logout: Callable):
        """
        Initialize main window.
        
        Args:
            parent: Parent widget
            app_controller: Application controller
            theme_manager: Theme manager
            settings_manager: Settings manager
            auth_manager: Authentication manager
            on_logout: Callback on logout
        """
        try:
            super().__init__(parent)
            self.app_controller = app_controller
            self.theme_manager = theme_manager
            self.settings_manager = settings_manager
            self.auth_manager = auth_manager
            self.on_logout = on_logout
            
            self.current_page = None
            self.status_update_running = True
            
            # Register as theme observer for automatic updates
            self.theme_manager.register_observer(self._on_theme_changed)
            
            self._setup_ui()
            self._show_page("dashboard")
            
            # Start background thread to update connection status
            self._start_status_update_thread()
            
            logger.info("Main window initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing main window: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _setup_ui(self):
        """Setup the main window UI."""
        # Configure frame with dynamic theme colors
        bg_color = "#0F1115" if self.theme_manager.is_dark_mode() else "#F5F5F7"
        self.configure(fg_color=bg_color)
        
        # Sidebar with dynamic theme colors
        sidebar_bg = "#121418" if self.theme_manager.is_dark_mode() else "#E5E5E7"
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color=sidebar_bg,
            width=80,
            corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # Sidebar buttons - filtered by permissions
        self.nav_buttons = {}
        all_nav_items = [
            ("dashboard", "monitor.png", "Dashboard", "view_dashboard"),
            ("ml", "generative.png", "ML Models", "view_ml_models"),
            ("data", "database.png", "Data", "view_sensor_data"),
            ("admin", "admin_setting.png", "Admin", "manage_users"),
            ("settings", "settings.png", "Settings", "view_settings"),
            ("logs", "logs.png", "Logs", "view_logs"),
            ("chat", "chat-ai.png", "Chat", None),
        ]
        
        # Icon mapping for navigation
        nav_icon_mapping = {
            "dashboard": "monitor.png",
            "ml": "generative.png",
            "data": "database.png",
            "admin": "admin_setting.png",
            "settings": "settings.png",
            "logs": "logs.png",
            "chat": "chat-ai.png",
        }
        
        # Filter navigation based on permissions
        nav_items = self._filter_navigation_items(all_nav_items)
        
        for i, (page_id, icon_file, label, _) in enumerate(nav_items):
            # Load icon using theme manager
            try:
                icon_img = self.theme_manager.load_icon(icon_file, size=(32, 32))
                btn = ctk.CTkButton(
                    self.sidebar,
                    text="",
                    image=icon_img,
                    width=60,
                    height=60,
                    fg_color="transparent",
                    hover_color="#1B1E24",
                    text_color="#8A909D",
                    corner_radius=0,
                    command=lambda p=page_id: self._show_page(p)
                )
            except Exception as e:
                logger.warning(f"Could not load icon {icon_file}: {e}")
                # Fallback to emoji
                emoji_map = {
                    "dashboard": "📊",
                    "ml": "🤖",
                    "data": "📊",
                    "admin": "⚙️",
                    "settings": "⚙️",
                    "logs": "📋",
                    "chat": "💬",
                }
                btn = ctk.CTkButton(
                    self.sidebar,
                    text=emoji_map.get(page_id, "•"),
                    width=60,
                    height=60,
                    fg_color="transparent",
                    hover_color="#1B1E24",
                    text_color="#8A909D",
                    font=("Roboto", 24),
                    corner_radius=0,
                    command=lambda p=page_id: self._show_page(p)
                )
            btn.pack(pady=(20 if i == 0 else 10, 0))
            self.nav_buttons[page_id] = btn
        
        # Theme toggle button with dynamic icon
        try:
            theme_icon = self.theme_manager.load_theme_toggle_icon(size=(32, 32))
            self.theme_btn = ctk.CTkButton(
                self.sidebar,
                text="",
                image=theme_icon,
                width=60,
                height=60,
                fg_color="transparent",
                hover_color="#1B1E24",
                text_color="#8A909D",
                corner_radius=0,
                command=self._toggle_theme
            )
        except Exception as e:
            logger.warning(f"Could not load theme toggle icon: {e}")
            self.theme_btn = ctk.CTkButton(
                self.sidebar,
                text="🌙",
                width=60,
                height=60,
                fg_color="transparent",
                hover_color="#1B1E24",
                text_color="#8A909D",
                font=("Roboto", 24),
                corner_radius=0,
                command=self._toggle_theme
            )
        self.theme_btn.pack(side="bottom", pady=20)
        
        # Logout button with icon
        try:
            logout_icon = self.theme_manager.load_icon("sign-out.png", size=(32, 32))
            self.logout_btn = ctk.CTkButton(
                self.sidebar,
                text="",
                image=logout_icon,
                width=60,
                height=60,
                fg_color="transparent",
                hover_color="#FF6B00",
                text_color="#8A909D",
                corner_radius=0,
                command=self.on_logout
            )
        except Exception as e:
            logger.warning(f"Could not load logout icon: {e}")
            self.logout_btn = ctk.CTkButton(
                self.sidebar,
                text="🚪",
                width=60,
                height=60,
                fg_color="transparent",
                hover_color="#FF6B00",
                text_color="#8A909D",
                font=("Roboto", 24),
                corner_radius=0,
                command=self.on_logout
            )
        self.logout_btn.pack(side="bottom", pady=10)
        
        # Main content area
        self.content_area = ctk.CTkFrame(self, fg_color="#0F1115")
        self.content_area.pack(side="right", fill="both", expand=True)
        
        # Header
        self._setup_header()
        
        # Page container
        self.page_container = ctk.CTkFrame(self.content_area, fg_color="#0F1115")
        self.page_container.pack(fill="both", expand=True, padx=20, pady=20)
    
    def _setup_header(self):
        """Setup the top header bar."""
        header = ctk.CTkFrame(
            self.content_area,
            fg_color="#121418",
            height=60,
            corner_radius=0
        )
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        
        # User info
        user = self.auth_manager.get_current_user()
        if user:
            user_label = ctk.CTkLabel(
                header,
                text=f"{user['full_name'] or user['username']} | {self.auth_manager.get_user_level_name()}",
                font=("Roboto", 12),
                text_color="#D0F235"
            )
            user_label.pack(side="right", padx=20)
        
        # Database connection status indicator
        self.db_status_label = ctk.CTkLabel(
            header,
            text="🔴 DB Server Offline",
            font=("Roboto", 11),
            text_color="#FF6B00"
        )
        self.db_status_label.pack(side="left", padx=20)
        
        # System status
        self.status_label = ctk.CTkLabel(
            header,
            text="System: Online",
            font=("Roboto", 12),
            text_color="#00FF88"
        )
        self.status_label.pack(side="left", padx=20)
        
        # Web Dashboard button with browser icon
        try:
            browser_icon_path = resource_path("assets/images/browser.png")
            if os.path.exists(browser_icon_path):
                browser_img = Image.open(browser_icon_path)
                browser_img = browser_img.resize((20, 20), Image.Resampling.LANCZOS)
                # Invert for dark mode (black to white)
                if browser_img.mode == 'RGBA':
                    r, g, b, a = browser_img.split()
                    rgb = Image.merge('RGB', (r, g, b))
                    inverted_rgb = ImageOps.invert(rgb)
                    browser_img = Image.merge('RGBA', inverted_rgb.split() + (a,))
                else:
                    browser_img = ImageOps.invert(browser_img)
                browser_photo = ctk.CTkImage(browser_img, size=(20, 20))
                web_dashboard_btn = ctk.CTkButton(
                    header,
                    text=" Web Dashboard",
                    image=browser_photo,
                    font=("Roboto", 11),
                    fg_color="#2C303B",
                    hover_color="#3C404B",
                    text_color="#FFFFFF",
                    corner_radius=6,
                    height=35,
                    width=150,
                    command=self._open_web_dashboard
                )
            else:
                # Fallback without icon
                web_dashboard_btn = ctk.CTkButton(
                    header,
                    text="🌐 Web Dashboard",
                    font=("Roboto", 11),
                    fg_color="#2C303B",
                    hover_color="#3C404B",
                    text_color="#FFFFFF",
                    corner_radius=6,
                    height=35,
                    width=150,
                    command=self._open_web_dashboard
                )
        except Exception as e:
            logger.warning(f"Could not load browser icon: {e}")
            # Fallback without icon
            web_dashboard_btn = ctk.CTkButton(
                header,
                text="🌐 Web Dashboard",
                font=("Roboto", 11),
                fg_color="#2C303B",
                hover_color="#3C404B",
                text_color="#FFFFFF",
                corner_radius=6,
                height=35,
                width=150,
                command=self._open_web_dashboard
            )
        web_dashboard_btn.pack(side="left", padx=10)
    
    def _show_page(self, page_id: str):
        """Show a specific page with optimized loading."""
        # Check permissions for admin page
        if page_id == "admin":
            user = self.auth_manager.get_current_user()
            if not user or not self._is_admin_user(user):
                logger.warning(f"Non-admin user attempted to access admin page")
                return
        
        # Update nav button states
        for pid, btn in self.nav_buttons.items():
            if pid == page_id:
                btn.configure(fg_color="#D0F235", text_color="#0F1115")
            else:
                btn.configure(fg_color="transparent", text_color="#8A909D")
        
        # Clear current page efficiently with memory cleanup
        if self.current_page:
            # Clear any resources held by the current page
            current = self.current_page
            if hasattr(current, 'cleanup'):
                current.cleanup()
            current.destroy()
            self.current_page = None
        
        # Optimized page loading with dictionary mapping
        page_configs = {
            "dashboard": {
                "module": "desktop_gui.ui.dashboard_page",
                "class": "DashboardPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            },
            "ml": {
                "module": "desktop_gui.ui.ml_page",
                "class": "MLPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            },
            "settings": {
                "module": "desktop_gui.ui.settings_page",
                "class": "SettingsPage",
                "args": [self.page_container, self.app_controller, self.settings_manager, self.theme_manager]
            },
            "logs": {
                "module": "desktop_gui.ui.logs_page",
                "class": "LogsPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            },
            "chat": {
                "module": "desktop_gui.ui.chat_page",
                "class": "ChatPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            },
            "admin": {
                "module": "desktop_gui.ui.admin_page",
                "class": "AdminPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            },
            "data": {
                "module": "desktop_gui.ui.data_diagnostics_page",
                "class": "DataDiagnosticsPage",
                "args": [self.page_container, self.app_controller, self.theme_manager]
            }
        }
        
        try:
            if page_id in page_configs:
                config = page_configs[page_id]
                module = __import__(config["module"], fromlist=[config["class"]])
                page_class = getattr(module, config["class"])
                self.current_page = page_class(*config["args"])
                self.current_page.pack(fill="both", expand=True)
                logger.info(f"Page shown: {page_id}")
            else:
                logger.error(f"Unknown page ID: {page_id}")
        except Exception as e:
            logger.error(f"Failed to load page {page_id}: {e}")
            # Show error page
            error_label = ctk.CTkLabel(
                self.page_container,
                text=f"Failed to load page: {str(e)}",
                text_color="#FF6B00"
            )
            error_label.pack(fill="both", expand=True)
    
    def _is_admin_user(self, user: dict) -> bool:
        """Check if user has admin role."""
        try:
            # Fallback to user_level check
            if user.get('user_level') == 5:
                return True
            
            db_manager = self.app_controller.engine.db
            with db_manager.get_session() as session:
                from database.models import User
                db_user = session.query(User).filter_by(username=user['username']).first()
                return db_user and db_user.is_admin() if db_user else False
        except Exception as e:
            logger.error(f"Error checking admin status: {e}")
            # Fallback to user_level check on error
            if user:
                return user.get('user_level') == 5
            return False
    
    def _filter_navigation_items(self, all_items: list) -> list:
        """Filter navigation items based on user permissions."""
        try:
            user = self.auth_manager.get_current_user()
            logger.info(f"Filtering navigation for user: {user}")
            
            if not user:
                # No user - show minimal items
                logger.warning("No user found, showing minimal navigation")
                return [item for item in all_items if item[3] is None]
            
            # Use app_controller.engine.db instead of db_manager
            db_manager = self.app_controller.engine.db
            with db_manager.get_session() as session:
                from database.models import User
                db_user = session.query(User).filter_by(username=user['username']).first()
                logger.info(f"Database user: {db_user}, has role: {db_user.role if db_user else None}")
                
                if db_user and db_user.is_admin():
                    # Admins see everything
                    logger.info("User is admin, showing all navigation items")
                    return all_items
                
                if not db_user or not db_user.role:
                    # No role - show items without permission requirements
                    logger.warning("User has no role, showing minimal navigation")
                    return [item for item in all_items if item[3] is None]
                
                # Filter based on role permissions
                user_perms = {p.permission_name for p in db_user.role.permissions}
                logger.info(f"User permissions: {user_perms}")
                filtered = []
                
                for item in all_items:
                    required_perm = item[3]
                    if not required_perm or required_perm in user_perms:
                        filtered.append(item)
                
                logger.info(f"Filtered navigation items: {[item[0] for item in filtered]}")
                return filtered
        except Exception as e:
            logger.error(f"Error filtering navigation items: {e}")
            import traceback
            traceback.print_exc()
            # On error, show items without permission requirements
            return [item for item in all_items if item[3] is None]
    
    def _toggle_theme(self):
        """Toggle between light and dark theme."""
        new_theme = self.theme_manager.toggle_theme()
        self.settings_manager.set_theme(new_theme)
        
        # Update CustomTkinter appearance
        if new_theme == "dark":
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
        
        # Update theme toggle button icon
        try:
            theme_icon = self.theme_manager.load_theme_toggle_icon(size=(32, 32))
            self.theme_btn.configure(image=theme_icon)
        except Exception as e:
            logger.warning(f"Could not update theme toggle icon: {e}")
            # Fallback to emoji
            self.theme_btn.configure(text="🌙" if new_theme == "dark" else "☀️")
        
        # Update main window colors
        self._update_theme_colors(new_theme)
    
    def _update_theme_colors(self, theme: str):
        """Update all widget colors based on theme."""
        is_dark = theme == "dark"
        
        # Color definitions using Catppuccin palette
        bg_primary = "#11111b" if is_dark else "#eff1f5"
        bg_secondary = "#181825" if is_dark else "#e6e9ef"
        bg_tertiary = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        accent = "#D0F235" if is_dark else "#00A651"
        
        # Update main frame
        self.configure(fg_color=bg_primary)
        
        # Update sidebar
        self.sidebar.configure(fg_color=bg_secondary)
        
        # Update content area
        self.content_area.configure(fg_color=bg_primary)
        
        # Update header
        for child in self.content_area.winfo_children():
            if isinstance(child, ctk.CTkFrame):
                child.configure(fg_color=bg_secondary)
                for grandchild in child.winfo_children():
                    if isinstance(grandchild, ctk.CTkLabel):
                        if "System" in grandchild.cget("text"):
                            grandchild.configure(text_color=accent)
                        else:
                            grandchild.configure(text_color=text_primary)
                    elif isinstance(grandchild, ctk.CTkButton):
                        grandchild.configure(
                            fg_color=("#3C404B", "#2C303B") if is_dark else ("#E5E5E7", "#D5D5D7"),
                            text_color=text_primary
                        )
        
        # Update page container
        self.page_container.configure(fg_color=bg_primary)
        
        # Update current page if exists
        if self.current_page and hasattr(self.current_page, '_update_theme_colors'):
            self.current_page._update_theme_colors(theme)
        
        # Force update of all widgets recursively
        self._update_widget_colors_recursive(self, theme)
    
    def _update_widget_colors_recursive(self, widget, theme: str):
        """Recursively update widget colors based on theme."""
        is_dark = theme == "dark"
        
        bg_primary = "#11111b" if is_dark else "#eff1f5"
        bg_secondary = "#181825" if is_dark else "#e6e9ef"
        bg_tertiary = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        try:
            if isinstance(widget, ctk.CTkFrame):
                current_fg = widget.cget("fg_color")
                if current_fg not in ["transparent"]:
                    widget.configure(fg_color=bg_tertiary)
                    if hasattr(widget, 'configure') and 'border_color' in widget.keys():
                        widget.configure(border_color=border_color)
            elif isinstance(widget, ctk.CTkLabel):
                widget.configure(text_color=text_primary)
            elif isinstance(widget, ctk.CTkButton):
                widget.configure(text_color=text_primary)
            elif isinstance(widget, ctk.CTkTextbox):
                widget.configure(
                    fg_color=("#FFFFFF", "#21252D"),
                    text_color=text_primary
                )
            
            for child in widget.winfo_children():
                self._update_widget_colors_recursive(child, theme)
        except Exception as e:
            pass
    
    def _on_theme_changed(self, theme: str):
        """Handle theme change notification from observer pattern."""
        logger.info(f"Theme changed to: {theme}")
        # Use after() to ensure UI update happens on main thread
        self.after(0, lambda: self._update_theme_colors(theme))
        # Update all sidebar icons with new theme
        self.after(0, lambda: self._update_sidebar_icons(theme))
    
    def _update_sidebar_icons(self, theme: str):
        """Update sidebar navigation icons when theme changes."""
        nav_icon_mapping = {
            "dashboard": "monitor.png",
            "ml": "generative.png",
            "data": "database.png",
            "admin": "admin_setting.png",
            "settings": "settings.png",
            "logs": "logs.png",
            "chat": "chat-ai.png",
        }
        
        for page_id, btn in self.nav_buttons.items():
            icon_file = nav_icon_mapping.get(page_id)
            if icon_file:
                try:
                    icon_img = self.theme_manager.load_icon(icon_file, size=(32, 32))
                    btn.configure(image=icon_img)
                except Exception as e:
                    logger.warning(f"Could not update icon for {page_id}: {e}")
        
        # Update theme toggle button
        try:
            theme_icon = self.theme_manager.load_theme_toggle_icon(size=(32, 32))
            self.theme_btn.configure(image=theme_icon)
        except Exception as e:
            logger.warning(f"Could not update theme toggle icon: {e}")
        
        # Update logout button
        try:
            logout_icon = self.theme_manager.load_icon("sign-out.png", size=(32, 32))
            self.logout_btn.configure(image=logout_icon)
        except Exception as e:
            logger.warning(f"Could not update logout icon: {e}")
    
    def _open_web_dashboard(self):
        """Open the web dashboard in the default browser and auto-launch Streamlit if needed."""
        import subprocess
        import sys
        import webbrowser
        import time
        from shared.logger import get_logger
        
        logger = get_logger(__name__)
        
        try:
            # Check if Streamlit is already running by checking the port
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', 8501))
            sock.close()
            
            if result != 0:
                # Port is not in use, launch Streamlit
                logger.info("Launching Streamlit web dashboard...")
                try:
                    # Launch Streamlit as subprocess without blocking GUI
                    subprocess.Popen(
                        [sys.executable, "-m", "streamlit", "run", "web_dashboard/app.py", "--server.port", "8501"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
                    )
                    logger.info("Streamlit subprocess launched")
                    
                    # Wait a moment for server to start
                    time.sleep(2)
                except Exception as e:
                    logger.error(f"Failed to launch Streamlit: {e}")
            else:
                logger.info("Streamlit already running on port 8501")
            
            # Open in browser
            webbrowser.open("http://localhost:8501")
            logger.info("Opening web dashboard in browser")
            
        except Exception as e:
            logger.error(f"Failed to open web dashboard: {e}")
            import traceback
            traceback.print_exc()
    
    def _start_status_update_thread(self):
        """Start background thread to update database connection status."""
        import threading
        import time
        
        def update_status():
            while self.status_update_running:
                try:
                    self._update_db_status()
                    time.sleep(5)  # Update every 5 seconds
                except Exception as e:
                    logger.error(f"Error updating status: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=update_status, daemon=True)
        thread.start()
        logger.info("Status update thread started")
    
    def _update_db_status(self):
        """Update database connection status indicator."""
        try:
            if not self.app_controller or not self.app_controller.engine:
                self._set_db_status("offline")
                return
            
            db = self.app_controller.engine.db
            if db and db.is_connected:
                self._set_db_status("online")
            else:
                self._set_db_status("offline")
        except Exception as e:
            logger.error(f"Error checking DB status: {e}")
            self._set_db_status("offline")
    
    def _set_db_status(self, status: str):
        """Update the DB status label."""
        if not hasattr(self, 'db_status_label'):
            return
        
        if status == "online":
            self.db_status_label.configure(text="🟢 DB Server Online", text_color="#00FF88")
        else:
            self.db_status_label.configure(text="🔴 DB Server Offline", text_color="#FF6B00")
    
    def destroy(self):
        """Clean up when window is destroyed."""
        self.status_update_running = False
        super().destroy()
