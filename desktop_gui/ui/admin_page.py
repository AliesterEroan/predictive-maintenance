"""
Admin Settings page for the desktop GUI.
Allows admins to manage roles, permissions, and user access.
"""

import sys
import customtkinter as ctk
from typing import Dict, Any
from pathlib import Path
from shared.logger import get_logger

logger = get_logger(__name__)


class AdminPage(ctk.CTkFrame):
    """Admin settings page for RBAC management."""
    
    def __init__(self, parent, app_controller, theme_manager=None):
        """
        Initialize admin page.
        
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
        
        # Initialize theme colors
        self._init_theme_colors()
        
        self._setup_ui()
        self._load_rbac_data()
    
    def _init_theme_colors(self):
        """Initialize theme colors as class variables."""
        is_dark = self.theme_manager.is_dark_mode()
        self.text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        self.card_bg = "#1e1e2e" if is_dark else "#ffffff"
        self.inner_bg = "#121418" if is_dark else "#f2f4f8"
        self.border_color = "#313244" if is_dark else "#dce0e8"
        self.button_bg = "#2C303B" if is_dark else "#e6e9ef"
        self.button_selected = "#00FF88" if is_dark else "#00CC6A"
        self.button_hover = "#00CC6A" if is_dark else "#00B761"
    
    def _get_resource_path(self, relative_path: str):
        """
        Get the absolute path to a resource file.
        Handles both development and PyInstaller environments.
        
        Args:
            relative_path: Relative path from project root
            
        Returns:
            Absolute Path or None if not found
        """
        try:
            if getattr(sys, 'frozen', False):
                # Running in PyInstaller bundle
                base_path = Path(sys._MEIPASS)
            else:
                # Running in development
                base_path = Path(__file__).resolve().parent.parent.parent
            
            resource_path = base_path / relative_path
            return resource_path if resource_path.exists() else None
        except Exception as e:
            logger.warning(f"Could not resolve resource path: {e}")
            return None
    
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
            
            for child in widget.winfo_children():
                self._update_widget_colors_recursive(child, theme)
        except Exception as e:
            pass
    
    def _setup_ui(self):
        """Setup the admin settings UI."""
        self.configure(fg_color="transparent")
        
        # Use pre-initialized theme colors
        # Theme colors are available as self.text_primary, self.card_bg, etc.
        
        # Title with admin icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        if self.theme_manager:
            try:
                admin_icon = self.theme_manager.load_icon("admin_setting.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=admin_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load admin icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Admin Settings",
            font=("Roboto", 24, "bold"),
            text_color=self.text_primary
        )
        title_label.pack(side="left")
        
        # Main content frame with tabs
        main_frame = ctk.CTkFrame(
            self,
            fg_color=self.card_bg,
            corner_radius=12,
            border_width=1,
            border_color=self.border_color
        )
        main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Tabview for different admin sections
        self.tabview = ctk.CTkTabview(
            main_frame,
            fg_color=self.inner_bg,
            segmented_button_fg_color=self.button_bg,
            segmented_button_selected_color=self.button_selected,
            segmented_button_selected_hover_color=self.button_hover,
            segmented_button_unselected_color=self.card_bg,
            segmented_button_unselected_hover_color=self.button_bg
        )
        self.tabview.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Create tabs
        self.tabview.add("Users")
        self.tabview.add("Roles")
        self.tabview.add("Permissions")
        
        # Setup each tab
        self._setup_users_tab()
        self._setup_roles_tab()
        self._setup_permissions_tab()
    
    def _setup_users_tab(self):
        """Setup the users management tab."""
        users_tab = self.tabview.tab("Users")
        
        # Header
        header_frame = ctk.CTkFrame(users_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="User Management",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Users list frame
        users_frame = ctk.CTkScrollableFrame(
            users_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        users_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.users_list_frame = users_frame
    
    def _setup_roles_tab(self):
        """Setup the roles management tab."""
        roles_tab = self.tabview.tab("Roles")
        
        # Header
        header_frame = ctk.CTkFrame(roles_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="Role Management",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Roles list frame
        roles_frame = ctk.CTkScrollableFrame(
            roles_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        roles_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.roles_list_frame = roles_frame
    
    def _setup_permissions_tab(self):
        """Setup the permissions management tab."""
        permissions_tab = self.tabview.tab("Permissions")
        
        # Header
        header_frame = ctk.CTkFrame(permissions_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="Permission Management",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Permissions list frame
        permissions_frame = ctk.CTkScrollableFrame(
            permissions_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        permissions_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.permissions_list_frame = permissions_frame
    
    def _load_rbac_data(self):
        """Load RBAC data from database."""
        try:
            db_manager = self.app_controller.db_manager
            
            with db_manager.get_session() as session:
                from database.models import User, Role, Permission
                
                # Load users
                users = session.query(User).all()
                self._display_users(users)
                
                # Load roles
                roles = session.query(Role).all()
                self._display_roles(roles)
                
                # Load permissions
                permissions = session.query(Permission).all()
                self._display_permissions(permissions)
                
        except Exception as e:
            logger.error(f"Failed to load RBAC data: {e}")
            self._show_error(f"Failed to load data: {str(e)}")
    
    def _display_users(self, users):
        """Display users in the users tab."""
        # Clear existing content
        for widget in self.users_list_frame.winfo_children():
            widget.destroy()
        
        for user in users:
            user_card = ctk.CTkFrame(
                self.users_list_frame,
                fg_color=self.card_bg,
                corner_radius=8,
                border_width=1,
                border_color=self.border_color
            )
            user_card.pack(fill="x", pady=5, padx=5)
            
            # User info
            info_frame = ctk.CTkFrame(user_card, fg_color="transparent")
            info_frame.pack(fill="x", padx=10, pady=8)
            
            ctk.CTkLabel(
                info_frame,
                text=user.username,
                font=("Roboto", 14, "bold"),
                text_color="#FFFFFF"
            ).pack(side="left")
            
            role_name = user.role.role_name if user.role else "No Role"
            ctk.CTkLabel(
                info_frame,
                text=f"Role: {role_name}",
                font=("Roboto", 12),
                text_color="#8A909D"
            ).pack(side="left", padx=(20, 0))
            
            # Role selector
            role_selector = ctk.CTkOptionMenu(
                user_card,
                values=["No Role", "ADMIN", "OPERATOR", "VIEWER"],
                width=150
            )
            role_selector.set(role_name)
            role_selector.pack(side="right", padx=10, pady=8)
    
    def _display_roles(self, roles):
        """Display roles in the roles tab."""
        # Clear existing content
        for widget in self.roles_list_frame.winfo_children():
            widget.destroy()
        
        for role in roles:
            role_card = ctk.CTkFrame(
                self.roles_list_frame,
                fg_color=self.card_bg,
                corner_radius=8,
                border_width=1,
                border_color=self.border_color
            )
            role_card.pack(fill="x", pady=5, padx=5)
            
            # Role info
            info_frame = ctk.CTkFrame(role_card, fg_color="transparent")
            info_frame.pack(fill="x", padx=10, pady=8)
            
            ctk.CTkLabel(
                info_frame,
                text=role.role_name,
                font=("Roboto", 14, "bold"),
                text_color="#FFFFFF"
            ).pack(side="left")
            
            perm_count = len(role.permissions) if role.permissions else 0
            ctk.CTkLabel(
                info_frame,
                text=f"{perm_count} permissions",
                font=("Roboto", 12),
                text_color="#8A909D"
            ).pack(side="left", padx=(20, 0))
            
            if role.is_system_role:
                ctk.CTkLabel(
                    info_frame,
                    text="System",
                    font=("Roboto", 10),
                    text_color="#FF6B00"
                ).pack(side="right", padx=10)
    
    def _display_permissions(self, permissions):
        """Display permissions in the permissions tab."""
        # Clear existing content
        for widget in self.permissions_list_frame.winfo_children():
            widget.destroy()
        
        # Group by category
        categories = {}
        for perm in permissions:
            cat = perm.category or "Other"
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(perm)
        
        for category, perms in categories.items():
            # Category header
            cat_label = ctk.CTkLabel(
                self.permissions_list_frame,
                text=category.upper(),
                font=("Roboto", 12, "bold"),
                text_color="#D0F235"
            )
            cat_label.pack(fill="x", pady=(10, 5), padx=10)
            
            for perm in perms:
                perm_card = ctk.CTkFrame(
                    self.permissions_list_frame,
                    fg_color=self.card_bg,
                    corner_radius=8,
                    border_width=1,
                    border_color=self.border_color
                )
                perm_card.pack(fill="x", pady=3, padx=5)
                
                ctk.CTkLabel(
                    perm_card,
                    text=perm.permission_name,
                    font=("Roboto", 12),
                    text_color="#FFFFFF"
                ).pack(side="left", padx=10, pady=6)
                
                ctk.CTkLabel(
                    perm_card,
                    text=perm.description or "",
                    font=("Roboto", 10),
                    text_color="#8A909D"
                ).pack(side="left", padx=(10, 0))
    
    def _show_error(self, message: str):
        """Show error message."""
        error_label = ctk.CTkLabel(
            self,
            text=f"Error: {message}",
            font=("Roboto", 12),
            text_color="#FF6B00"
        )
        error_label.pack(pady=10)
