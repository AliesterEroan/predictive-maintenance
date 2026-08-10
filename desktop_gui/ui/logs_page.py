"""
Logs page for the desktop GUI.
Displays system logs and audit history.
"""

import customtkinter as ctk
from shared.logger import get_logger

logger = get_logger(__name__)


class LogsPage(ctk.CTkFrame):
    """Logs page for viewing system and audit logs."""
    
    def __init__(self, parent, app_controller, theme_manager=None):
        """
        Initialize logs page.
        
        Args:
            parent: Parent widget
            app_controller: Application controller
            theme_manager: Theme manager (optional)
        """
        super().__init__(parent)
        self.app_controller = app_controller
        self.theme_manager = theme_manager
        
        # Register as theme observer for automatic updates
        if self.theme_manager:
            self.theme_manager.register_observer(self._on_theme_changed)
        
        self._setup_ui()
        self._load_logs()
    
    def _setup_ui(self):
        """Setup the logs UI."""
        self.configure(fg_color="transparent")
        
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        
        # Title with logs icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        if self.theme_manager:
            try:
                logs_icon = self.theme_manager.load_icon("logs.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=logs_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load logs icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Logs & History",
            font=("Roboto", 24, "bold"),
            text_color=text_primary
        )
        title_label.pack(side="left")
        
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        inner_bg = "#121418" if is_dark else "#f2f4f8"
        border_color = "#313244" if is_dark else "#dce0e8"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        # Filter tabs
        filter_frame = ctk.CTkFrame(self, fg_color=card_bg, corner_radius=8)
        filter_frame.pack(fill="x", pady=(0, 20))
        
        self.filter_segment = ctk.CTkSegmentedButton(
            filter_frame,
            values=["Audit Logs", "System Logs"],
            command=self._on_filter_change
        )
        self.filter_segment.pack(padx=15, pady=10)
        
        # Logs display
        self.logs_text = ctk.CTkTextbox(
            self,
            fg_color=inner_bg,
            text_color=text_secondary,
            font=("Consolas", 10)
        )
        self.logs_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            self,
            text="Refresh",
            fg_color=card_bg,
            hover_color=border_color,
            text_color=text_primary,
            height=35,
            corner_radius=8,
            command=self._load_logs
        )
        refresh_btn.pack(pady=10)
    
    def _on_filter_change(self, value: str):
        """Handle filter change."""
        self._load_logs()
    
    def _load_logs(self):
        """Load logs based on current filter."""
        print("DEBUG: Refresh Logs button clicked")
        self.logs_text.delete("1.0", "end")
        
        filter_type = self.filter_segment.get()
        
        if filter_type == "Audit Logs":
            logs = self.app_controller.get_audit_logs(limit=50)
            for log in logs:
                timestamp = log["timestamp"].strftime("%Y-%m-%d %H:%M:%S") if log.get("timestamp") else "N/A"
                action = log.get("action") or "N/A"
                details = log.get("details") or ""
                user = f"User: {log['user_id']}" if log.get("user_id") else "System"
                
                self.logs_text.insert("end", f"[{timestamp}] {action} - {user}\n")
                if details:
                    self.logs_text.insert("end", f"    {details}\n")
                self.logs_text.insert("end", "\n")
        else:
            # System logs from file
            try:
                from pathlib import Path
                log_file = Path("logs/system.log")
                if log_file.exists():
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        # Show last 100 lines
                        for line in lines[-100:]:
                            self.logs_text.insert("end", line)
                else:
                    self.logs_text.insert("end", "No system logs found.")
            except Exception as e:
                self.logs_text.insert("end", f"Error loading system logs: {e}")
        
        self.logs_text.see("end")
    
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
