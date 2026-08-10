"""
Main entry point for the Industry 4.0 Predictive Maintenance System Desktop GUI.
Built with CustomTkinter with cyber-minimalist dark theme.
"""

import sys
import os
import customtkinter as ctk
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

from desktop_gui.core.app_controller import AppController
from desktop_gui.core.theme_manager import DesktopThemeManager
from desktop_gui.core.settings_manager import DesktopSettingsManager
from desktop_gui.core.auth_manager import DesktopAuthManager
from desktop_gui.ui.login_screen import LoginScreen
from desktop_gui.ui.main_window import MainWindow
from shared.logger import get_logger

logger = get_logger(__name__)


class PredictiveMaintenanceApp:
    """Main application class."""
    
    def __init__(self):
        """Initialize the application."""
        logger.info("Starting Industry 4.0 Predictive Maintenance System Desktop GUI")
        
        # Initialize managers
        self.app_controller = AppController()
        self.theme_manager = DesktopThemeManager()
        self.settings_manager = DesktopSettingsManager(self.app_controller)
        self.auth_manager = DesktopAuthManager(self.app_controller)
        
        # Check database connection status
        if not getattr(self.app_controller, 'db_connected', True):
            logger.warning("Database connection unavailable - application running in offline mode")
            # Show warning dialog to user
            import tkinter.messagebox as messagebox
            messagebox.showwarning(
                "Database Connection Warning",
                "Could not connect to MySQL server. The application will run in offline mode.\n\n"
                "Please ensure MySQL is running if you need full functionality.\n"
                "You can start MySQL manually or the application will attempt to auto-start it."
            )
        
        # Set CustomTkinter theme
        self._apply_theme()
        
        # Create main window
        self.root = ctk.CTk()
        self.root.title("Industry 4.0 Predictive Maintenance System")
        self.root.geometry("1400x900")
        
        # Set window icon (using underlying tkinter window)
        try:
            icon_path = resource_path("assets/images/maintenance.png")
            if os.path.exists(icon_path):
                from PIL import Image
                icon = Image.open(icon_path)
                # Create ICO file for Windows title bar
                ico_path = resource_path("assets/images/maintenance.ico")
                if not os.path.exists(ico_path):
                    icon.save(ico_path, format='ICO', sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
                # Set icon on the underlying tkinter window
                self.root.wm_iconbitmap(ico_path)
        except Exception as e:
            logger.warning(f"Could not set window icon: {e}")
        
        # Show login screen first
        self.current_frame = None
        self.show_login_screen()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        logger.info("Desktop GUI initialized")
    
    def _apply_theme(self):
        """Apply the current theme to CustomTkinter."""
        theme = self.settings_manager.get_theme()
        self.theme_manager.set_theme(theme)
        
        if theme == "dark":
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
        
        # Apply custom colors
        theme_config = self.theme_manager.get_customtkinter_config()
        ctk.set_default_color_theme("blue")  # Will be overridden by custom styling
    
    def show_login_screen(self):
        """Show the login screen."""
        if self.current_frame:
            self.current_frame.destroy()
        
        self.current_frame = LoginScreen(
            self.root,
            self.auth_manager,
            self.theme_manager,
            self.on_login_success
        )
        self.current_frame.pack(fill="both", expand=True)
    
    def on_login_success(self, user_data: dict):
        """Handle successful login."""
        logger.info(f"Login successful for user: {user_data['username']}")
        
        try:
            if self.current_frame:
                self.current_frame.destroy()
            
            # Show main window
            self.current_frame = MainWindow(
                self.root,
                self.app_controller,
                self.theme_manager,
                self.settings_manager,
                self.auth_manager,
                self.on_logout
            )
            self.current_frame.pack(fill="both", expand=True)
            logger.info("Main window displayed successfully")
        except Exception as e:
            logger.error(f"Error displaying main window: {e}")
            import traceback
            traceback.print_exc()
            # Show error message
            import tkinter.messagebox as messagebox
            messagebox.showerror("Error", f"Failed to load dashboard: {e}")
    
    def on_logout(self):
        """Handle logout."""
        logger.info("User logged out")
        self.auth_manager.logout()
        self.show_login_screen()
    
    def on_close(self):
        """Handle window close event with fast exit."""
        logger.info("Closing application (fast mode)")
        
        # Shutdown app controller with timeout
        try:
            self.app_controller.shutdown()
        except Exception as e:
            logger.warning(f"Error during shutdown: {e}")
        
        # Destroy window immediately
        self.root.destroy()
        
        # Force exit immediately
        import os
        os._exit(0)
    
    def run(self):
        """Run the application main loop."""
        logger.info("Starting main loop")
        self.root.mainloop()


def main():
    """Main entry point."""
    try:
        app = PredictiveMaintenanceApp()
        app.run()
    except Exception as e:
        logger.error(f"Application error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
