"""
Settings page for the desktop GUI.
Allows users to configure application settings.
"""

import customtkinter as ctk
import webbrowser
from shared.logger import get_logger

logger = get_logger(__name__)


class SettingsPage(ctk.CTkFrame):
    """Settings page for application configuration."""
    
    def __init__(self, parent, app_controller, settings_manager, theme_manager):
        """
        Initialize settings page.
        
        Args:
            parent: Parent widget
            app_controller: Application controller
            settings_manager: Settings manager
            theme_manager: Theme manager
        """
        super().__init__(parent)
        self.app_controller = app_controller
        self.settings_manager = settings_manager
        self.theme_manager = theme_manager
        
        # Register as theme observer for automatic updates
        if self.theme_manager:
            self.theme_manager.register_observer(self._on_theme_changed)
        
        # Initialize theme colors
        self._init_theme_colors()
        
        self._setup_ui()
        self._load_settings()
    
    def _init_theme_colors(self):
        """Initialize theme colors as class variables."""
        is_dark = self.theme_manager.is_dark_mode()
        self.text_primary = "#ffffff" if is_dark else "#1e1e2e"
        self.card_bg = "#1e1e2e" if is_dark else "#ffffff"
        self.inner_bg = "#21252D" if is_dark else "#f2f4f8"
        self.border_color = "#313244" if is_dark else "#dce0e8"
        self.text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        self.button_selected = "#D0F235" if is_dark else "#00A651"
    
    def _setup_ui(self):
        """Setup the settings UI."""
        self.configure(fg_color="transparent")
        
        # Title with settings icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        if self.theme_manager:
            try:
                settings_icon = self.theme_manager.load_icon("settings.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=settings_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load settings icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Settings",
            font=("Roboto", 24, "bold"),
            text_color=self.text_primary
        )
        title_label.pack(side="left")
        
        # Settings container
        settings_container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            label_text="Application Settings"
        )
        settings_container.pack(fill="both", expand=True)
        
        # Use pre-initialized theme colors
        # Theme colors are available as self.text_primary, self.card_bg, etc.
        
        # Theme setting
        self._add_setting_section(settings_container, "Appearance")
        
        theme_frame = ctk.CTkFrame(settings_container, fg_color=self.card_bg, corner_radius=8)
        theme_frame.pack(fill="x", pady=5)
        
        theme_label = ctk.CTkLabel(
            theme_frame,
            text="Theme",
            font=("Roboto", 12),
            text_color=self.text_secondary
        )
        theme_label.pack(side="left", padx=15, pady=10)
        
        self.theme_switch = ctk.CTkSegmentedButton(
            theme_frame,
            values=["Dark", "Light"],
            command=self._on_theme_change
        )
        self.theme_switch.pack(side="right", padx=15, pady=10)
        
        # Refresh interval setting
        self._add_setting_section(settings_container, "Data")
        
        refresh_frame = ctk.CTkFrame(settings_container, fg_color=self.card_bg, corner_radius=8)
        refresh_frame.pack(fill="x", pady=5)
        
        refresh_label = ctk.CTkLabel(
            refresh_frame,
            text="Refresh Interval (seconds)",
            font=("Roboto", 12),
            text_color=self.text_secondary
        )
        refresh_label.pack(side="left", padx=15, pady=10)
        
        self.refresh_entry = ctk.CTkEntry(
            refresh_frame,
            width=100,
            fg_color=self.inner_bg,
            border_color=self.border_color,
            text_color=self.text_primary
        )
        self.refresh_entry.pack(side="right", padx=15, pady=10)
        
        # About/Update section
        self._add_setting_section(settings_container, "About")
        
        about_frame = ctk.CTkFrame(settings_container, fg_color=self.card_bg, corner_radius=8)
        about_frame.pack(fill="x", pady=5)
        
        version_label = ctk.CTkLabel(
            about_frame,
            text="Version: 1.0.0 (2026)",
            font=("Roboto", 12),
            text_color=self.text_secondary
        )
        version_label.pack(side="left", padx=15, pady=10)
        
        check_update_btn = ctk.CTkButton(
            about_frame,
            text="Check for Updates",
            fg_color=self.card_bg,
            hover_color=self.border_color,
            text_color=self.text_primary,
            width=120,
            height=30,
            corner_radius=6,
            command=self._check_for_updates
        )
        check_update_btn.pack(side="right", padx=15, pady=10)
        
        # Credits section
        self._add_setting_section(settings_container, "Credits")
        
        credits_frame = ctk.CTkFrame(settings_container, fg_color=self.card_bg, corner_radius=8)
        credits_frame.pack(fill="x", pady=5)
        
        credits_content = ctk.CTkLabel(
            credits_frame,
            text="AliesterEroan",
            font=("Roboto", 12, "bold"),
            text_color=self.button_selected,
            cursor="hand2"
        )
        credits_content.pack(side="left", padx=15, pady=10)
        credits_content.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/AliesterEroan"))
        
        github_btn = ctk.CTkButton(
            credits_frame,
            text="GitHub Profile",
            fg_color=self.card_bg,
            hover_color=self.border_color,
            text_color=self.text_primary,
            width=120,
            height=30,
            font=("Roboto", 11),
            corner_radius=6,
            command=lambda: webbrowser.open("https://github.com/AliesterEroan")
        )
        github_btn.pack(side="right", padx=15, pady=10)
        
        # Save button
        save_btn = ctk.CTkButton(
            self,
            text="Save Settings",
            fg_color="#D0F235",
            hover_color="#E0F345",
            text_color="#0F1115",
            font=("Roboto", 14, "bold"),
            height=40,
            corner_radius=8,
            command=self._save_settings
        )
        save_btn.pack(pady=20)
    
    def _add_setting_section(self, parent, title: str):
        """Add a section header."""
        section_label = ctk.CTkLabel(
            parent,
            text=title,
            font=("Roboto", 14, "bold"),
            text_color="#D0F235"
        )
        section_label.pack(fill="x", pady=(20, 10))
    
    def _load_settings(self):
        """Load current settings into UI."""
        # Theme
        theme = self.settings_manager.get_theme()
        self.theme_switch.set("Dark" if theme == "dark" else "Light")
        
        # Refresh interval
        interval = self.settings_manager.get_refresh_interval()
        self.refresh_entry.insert(0, str(interval))
    
    def _on_theme_change(self, value: str):
        """Handle theme change."""
        theme = value.lower()
        self.settings_manager.set_theme(theme)
        self.theme_manager.set_theme(theme)
        
        # Update CustomTkinter appearance
        if theme == "dark":
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
        
        # Trigger UI refresh for all widgets
        self._update_theme_colors(theme)
    
    def _on_theme_changed(self, theme_name: str):
        """Callback triggered by ThemeManager on theme toggle."""
        if hasattr(self, '_update_theme_colors'):
            self._update_theme_colors(theme_name)
    
    def _update_theme_colors(self, theme: str):
        """Update widget colors based on theme."""
        is_dark = theme == "dark"
        
        # Catppuccin palette
        bg_primary = "#11111b" if is_dark else "#eff1f5"
        bg_secondary = "#181825" if is_dark else "#e6e9ef"
        bg_tertiary = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        accent = "#D0F235" if is_dark else "#00A651"
        
        self.configure(fg_color=bg_primary)
        
        # Update all child widgets recursively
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
            elif isinstance(widget, ctk.CTkEntry):
                widget.configure(
                    fg_color=("#FFFFFF", "#21252D"),
                    border_color=("#CCCCCC", "#2C303B"),
                    text_color=text_primary
                )
            
            for child in widget.winfo_children():
                self._update_widget_colors_recursive(child, theme)
        except Exception as e:
            pass
    
    def _save_settings(self):
        """Save settings."""
        try:
            print("DEBUG: Save Settings button clicked")
            # Refresh interval
            interval = float(self.refresh_entry.get())
            self.settings_manager.set_refresh_interval(interval)
            
            logger.info("Settings saved")
            print("DEBUG: Settings saved successfully")
        except ValueError:
            logger.error("Invalid refresh interval")
            print("DEBUG: Invalid refresh interval")
    
    def _check_for_updates(self):
        """Check for application updates."""
        print("DEBUG: Check for Updates button clicked")
        import requests
        from shared.constants import GITHUB_URL
        
        try:
            # Check GitHub for latest release
            api_url = "https://api.github.com/repos/AliesterEroan/predictive-maintenance/releases/latest"
            response = requests.get(api_url, timeout=5)
            
            if response.status_code == 200:
                release_data = response.json()
                latest_version = release_data.get("tag_name", "1.0.0")
                current_version = "1.0.0"
                
                if latest_version != current_version:
                    import customtkinter as ctk
                    from tkinter import messagebox
                    
                    messagebox.showinfo(
                        "Update Available",
                        f"New version {latest_version} is available!\n\nCurrent version: {current_version}\n\nVisit {GITHUB_URL} to download."
                    )
                else:
                    import customtkinter as ctk
                    from tkinter import messagebox
                    
                    messagebox.showinfo("No Updates", "You are using the latest version (1.0.0)")
            else:
                import customtkinter as ctk
                from tkinter import messagebox
                
                messagebox.showinfo("Update Check", "Unable to check for updates. Please check manually on GitHub.")
                
        except Exception as e:
            logger.error(f"Failed to check for updates: {e}")
            import customtkinter as ctk
            from tkinter import messagebox
            
            messagebox.showerror("Error", f"Failed to check for updates: {str(e)}")
