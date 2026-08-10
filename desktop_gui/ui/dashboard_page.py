"""
Dashboard page for the desktop GUI.
Displays machine status, sensor gauges, and KPIs.
"""

import sys
import customtkinter as ctk
from typing import Optional
from pathlib import Path
from shared.logger import get_logger

logger = get_logger(__name__)


class DashboardPage(ctk.CTkFrame):
    """Dashboard page with machine overview and gauges."""
    
    def __init__(self, parent, app_controller, theme_manager):
        """
        Initialize dashboard page.
        
        Args:
            parent: Parent widget
            app_controller: Application controller
            theme_manager: Theme manager
        """
        super().__init__(parent)
        self.app_controller = app_controller
        self.theme_manager = theme_manager
        
        # Register as theme observer for automatic updates
        self.theme_manager.register_observer(self._on_theme_changed)
        
        self._setup_ui()
        # Check simulation state on render and show appropriate view
        if self.app_controller.is_simulation_running():
            self._load_data()
            # Update button visibility after UI is set up
            self.after(100, self._update_button_visibility)
        else:
            self._show_empty_state()
            # Update button visibility after UI is set up
            self.after(100, self._update_button_visibility)
    
    def _update_button_visibility(self):
        """Update button visibility based on simulation state."""
        if hasattr(self, 'start_sim_btn') and hasattr(self, 'stop_sim_btn'):
            if self.app_controller.is_simulation_running():
                self.start_sim_btn.pack_forget()  # Hide start button
                self.stop_sim_btn.pack(side="left", padx=5)  # Show stop button
            else:
                self.stop_sim_btn.pack_forget()  # Hide stop button
                self.start_sim_btn.pack(side="left", padx=5)  # Show start button
    
    def _get_resource_path(self, relative_path: str) -> Optional[Path]:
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
        accent = "#D0F235" if is_dark else "#00A651"
        
        self.configure(fg_color=bg_primary)
        
        # Update button colors based on theme (only if visible)
        try:
            if hasattr(self, 'start_sim_btn') and self.start_sim_btn.winfo_ismapped():
                self.start_sim_btn.configure(
                    fg_color="#2C303B" if is_dark else "#e6e9ef",
                    hover_color="#3C404B" if is_dark else "#d5d5d7",
                    text_color="#FFFFFF" if is_dark else "#4c4f69"
                )
            if hasattr(self, 'stop_sim_btn') and self.stop_sim_btn.winfo_ismapped():
                self.stop_sim_btn.configure(
                    fg_color="#FF4757" if is_dark else "#dc3545",
                    hover_color="#FF6B7A" if is_dark else "#e85565",
                    text_color="#FFFFFF"
                )
        except Exception:
            pass  # Buttons might not be visible yet
        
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
                # Update frame background
                current_fg = widget.cget("fg_color")
                if current_fg not in ["transparent"]:
                    widget.configure(fg_color=bg_tertiary if "kpi" in str(widget).lower() else bg_secondary)
                    if hasattr(widget, 'configure') and 'border_color' in widget.keys():
                        widget.configure(border_color=border_color)
            
            elif isinstance(widget, ctk.CTkLabel):
                # Update label text color
                widget.configure(text_color=text_primary)
            
            elif isinstance(widget, ctk.CTkButton):
                # Update button colors
                widget.configure(text_color=text_primary)
            
            # Recursively update children
            for child in widget.winfo_children():
                self._update_widget_colors_recursive(child, theme)
        except Exception as e:
            # Some widgets may not support these options
            pass
    
    def _setup_ui(self):
        """Setup the dashboard UI."""
        self.configure(fg_color="transparent")
        
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        
        # KPI Header with monitor icon
        kpi_frame = ctk.CTkFrame(
            self,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=border_color
        )
        kpi_frame.pack(fill="x", pady=(0, 20))
        
        # Add monitor icon to header using theme manager
        try:
            icon_img = self.theme_manager.load_icon("monitor.png", size=(32, 32))
            icon_label = ctk.CTkLabel(kpi_frame, image=icon_img, text="")
            icon_label.pack(side="left", padx=(15, 10))
        except Exception as e:
            logger.warning(f"Could not load monitor icon: {e}")
        
        # Title label
        title_label = ctk.CTkLabel(
            kpi_frame,
            text="Dashboard",
            font=("Roboto", 18, "bold"),
            text_color="#cdd6f4" if is_dark else "#4c4f69"
        )
        title_label.pack(side="left", padx=10)
        
        # KPI labels (idle state)
        kpi_data = [
            ("Active Machines", "0/0", "#00FF88"),
            ("Avg Temperature", "N/A °C", "#D0F235"),
            ("System Health", "N/A", "#00FF88"),
            ("Anomalies Today", "0", "#FF6B00")
        ]
        
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        for i, (label, value, color) in enumerate(kpi_data):
            kpi_container = ctk.CTkFrame(kpi_frame, fg_color="transparent")
            kpi_container.pack(side="left", expand=True, fill="both", padx=10, pady=15)
            
            kpi_label = ctk.CTkLabel(
                kpi_container,
                text=label,
                font=("Roboto", 11),
                text_color=text_secondary
            )
            kpi_label.pack()
            
            kpi_value = ctk.CTkLabel(
                kpi_container,
                text=value,
                font=("Roboto", 18, "bold"),
                text_color=color
            )
            kpi_value.pack(pady=(5, 0))
        
        # Main content area with machine cards
        self.cards_container = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_container.pack(fill="both", expand=True)
        
        # Machine cards will be added dynamically
        self.machine_cards = []
    
    def _load_data(self):
        """Load dashboard data."""
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        machines = self.app_controller.get_machines()
        
        # Clear existing cards
        for card in self.machine_cards:
            card.destroy()
        self.machine_cards = []
        
        # Show empty state if no machines
        if not machines:
            self._show_empty_state()
            return
        
        # Create machine cards
        for i, machine in enumerate(machines):
            card = self._create_machine_card(machine)
            row = i // 3
            col = i % 3
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            self.machine_cards.append(card)
        
        # Configure grid weights
        for i in range(3):
            self.cards_container.grid_columnconfigure(i, weight=1)
    
    def _show_empty_state(self):
        """Show empty state when no machines are connected."""
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        empty_frame = ctk.CTkFrame(
            self.cards_container,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=border_color
        )
        empty_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Empty state icon using no-connection.png
        try:
            icon_img = self.theme_manager.load_icon("no-connection.png", size=(128, 128))
            icon_label = ctk.CTkLabel(empty_frame, image=icon_img, text="")
            icon_label.pack(pady=(40, 20))
        except Exception as e:
            logger.warning(f"Could not load no-connection icon: {e}")
            # Fallback to emoji
            icon_label = ctk.CTkLabel(
                empty_frame,
                text="🔌",
                font=("Roboto", 60)
            )
            icon_label.pack(pady=(40, 20))
        
        # Empty state message
        message_label = ctk.CTkLabel(
            empty_frame,
            text="No Machines Connected",
            font=("Roboto", 20, "bold"),
            text_color="#FFFFFF"
        )
        message_label.pack(pady=(0, 10))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            empty_frame,
            text="Connect machines or start sensor simulation to begin monitoring",
            font=("Roboto", 12),
            text_color=text_secondary
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Action buttons
        button_frame = ctk.CTkFrame(empty_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Add machine button
        add_machine_btn = ctk.CTkButton(
            button_frame,
            text="Add Machine",
            fg_color="#D0F235" if is_dark else "#00A651",
            hover_color="#E0F345" if is_dark else "#00B761",
            text_color="#0F1115",
            font=("Roboto", 12, "bold"),
            corner_radius=8,
            width=150,
            height=40,
            command=self._add_machine
        )
        add_machine_btn.pack(side="left", padx=5)
        
        # Start simulation button
        self.start_sim_btn = ctk.CTkButton(
            button_frame,
            text="Start Simulation",
            fg_color="#2C303B" if is_dark else "#e6e9ef",
            hover_color="#3C404B" if is_dark else "#d5d5d7",
            text_color="#FFFFFF" if is_dark else "#4c4f69",
            font=("Roboto", 12),
            corner_radius=8,
            width=150,
            height=40,
            command=self._start_simulation
        )
        self.start_sim_btn.pack(side="left", padx=5)
        
        # Stop simulation button (hidden initially using grid_remove)
        self.stop_sim_btn = ctk.CTkButton(
            button_frame,
            text="Stop Simulation",
            fg_color="#FF4757" if is_dark else "#dc3545",
            hover_color="#FF6B7A" if is_dark else "#e85565",
            text_color="#FFFFFF",
            font=("Roboto", 12),
            corner_radius=8,
            width=150,
            height=40,
            command=self._stop_simulation
        )
        self.stop_sim_btn.pack(side="left", padx=5)
        self.stop_sim_btn.pack_forget()  # Hide initially
    
    def _create_machine_card(self, machine) -> ctk.CTkFrame:
        """Create a machine status card."""
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        inner_bg = "#21252D" if is_dark else "#f2f4f8"
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        button_bg = "#2C303B" if is_dark else "#e6e9ef"
        button_hover = "#3C404B" if is_dark else "#d5d5d7"
        button_text = "#FFFFFF" if is_dark else "#4c4f69"
        
        card = ctk.CTkFrame(
            self.cards_container,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=border_color
        )
        
        # Machine name
        name_label = ctk.CTkLabel(
            card,
            text=machine["name"],
            font=("Roboto", 14, "bold"),
            text_color=text_primary
        )
        name_label.pack(pady=(15, 5))
        
        # Machine ID
        id_label = ctk.CTkLabel(
            card,
            text=machine["machine_id"],
            font=("Roboto", 10),
            text_color=text_secondary
        )
        id_label.pack(pady=(0, 10))
        
        # Status indicator
        status_colors = {
            "OPERATIONAL": "#00FF88",
            "MAINTENANCE": "#FF6B00",
            "OFFLINE": "#4A505A",
            "WARNING": "#FFA500"
        }
        status_color = status_colors.get(machine["status"], "#4A505A")
        
        status_frame = ctk.CTkFrame(card, fg_color="transparent")
        status_frame.pack(pady=10)
        
        status_dot = ctk.CTkLabel(
            status_frame,
            text="●",
            font=("Roboto", 20),
            text_color=status_color
        )
        status_dot.pack(side="left", padx=5)
        
        status_label = ctk.CTkLabel(
            status_frame,
            text=machine["status"],
            font=("Roboto", 11),
            text_color=status_color
        )
        status_label.pack(side="left")
        
        # Sensor readings placeholder
        readings_frame = ctk.CTkFrame(card, fg_color=inner_bg, corner_radius=8)
        readings_frame.pack(fill="x", padx=15, pady=10)
        
        # Get latest reading
        latest = self.app_controller.get_sensor_readings(machine["machine_id"], limit=1)
        if latest:
            reading = latest[0]
            vib = reading.get("vibration_hz") if reading.get("vibration_hz") else "N/A"
            temp = reading.get("temperature_c") if reading.get("temperature_c") else "N/A"
            press = reading.get("pressure_bar") if reading.get("pressure_bar") else "N/A"
        else:
            vib = temp = press = "N/A"
        
        # Reading labels
        self._add_reading_label(readings_frame, "Vibration", f"{vib} Hz", 0)
        self._add_reading_label(readings_frame, "Temperature", f"{temp} °C", 1)
        self._add_reading_label(readings_frame, "Pressure", f"{press} bar", 2)
        
        # View details button
        details_btn = ctk.CTkButton(
            card,
            text="View Details",
            fg_color=button_bg,
            hover_color=button_hover,
            text_color=button_text,
            height=35,
            corner_radius=8,
            command=lambda m_id=machine["machine_id"]: self._show_machine_details(m_id)
        )
        details_btn.pack(fill="x", padx=15, pady=(0, 15))
        
        return card
    
    def _add_reading_label(self, parent, label: str, value: str, row: int):
        """Add a sensor reading label."""
        is_dark = self.theme_manager.is_dark_mode()
        text_secondary = "#a6adc8" if is_dark else "#6c6f85"
        
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=0, sticky="ew", padx=10, pady=5)
        parent.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(
            frame,
            text=label,
            font=("Roboto", 9),
            text_color=text_secondary
        )
        lbl.pack(side="left")
        
        val = ctk.CTkLabel(
            frame,
            text=value,
            font=("Roboto", 10, "bold"),
            text_color="#D0F235"
        )
        val.pack(side="right")
    
    def _show_machine_details(self, machine_id: str):
        """Show machine details (placeholder)."""
        logger.info(f"Show details for machine: {machine_id}")
        # TODO: Implement machine details popup
    
    def _add_machine(self):
        """Add a new machine (placeholder)."""
        logger.info("Add Machine button clicked")
        # TODO: Implement add machine dialog
    
    def _start_simulation(self):
        """Start the sensor simulation for all machines using app controller."""
        try:
            logger.info("Start Simulation button clicked")
            print("DEBUG: Start Simulation button clicked")  # Debug print
            
            # Clear empty state first
            for widget in self.cards_container.winfo_children():
                widget.destroy()
            
            # Start simulation through app controller for persistent state
            self.app_controller.start_simulation_manager(callback=self._on_sensor_reading)
            
            # Get machines for UI update
            machines = self.app_controller.get_machines()
            
            # Update UI immediately using after() for thread safety
            self.after(0, lambda: self._update_machine_counter(len(machines), len(machines)))
            self.after(0, self._load_data)
            
            # Update button visibility using the new method
            self.after(0, self._update_button_visibility)
            
            logger.info(f"Simulation started for {len(machines)} machines")
            print(f"DEBUG: Simulation started for {len(machines)} machines")
            
        except Exception as e:
            logger.error(f"Failed to start simulation: {e}")
            import traceback
            traceback.print_exc()
            print(f"DEBUG: Failed to start simulation: {e}")
    
    def _stop_simulation(self):
        """Stop the sensor simulation for all machines."""
        try:
            logger.info("Stop Simulation button clicked")
            print("DEBUG: Stop Simulation button clicked")
            
            # Stop simulation through app controller
            self.app_controller.stop_simulation_manager()
            
            # Update button visibility using the new method
            self.after(0, self._update_button_visibility)
            
            # Show empty state after stopping
            self.after(0, self._show_empty_state)
            
            logger.info("Simulation stopped")
            print("DEBUG: Simulation stopped")
            
        except Exception as e:
            logger.error(f"Failed to stop simulation: {e}")
            import traceback
            traceback.print_exc()
            print(f"DEBUG: Failed to stop simulation: {e}")
    
    def _on_sensor_reading(self, reading: dict):
        """Handle incoming sensor reading from simulation."""
        # Update machine card with new reading
        # This would typically update the specific machine card in real-time
        pass
    
    def _update_machine_counter(self, active: int, total: int):
        """Update the machine counter in the KPI header."""
        # Find and update the KPI label
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkFrame):
                        for kpi_child in child.winfo_children():
                            if isinstance(kpi_child, ctk.CTkFrame):
                                for label in kpi_child.winfo_children():
                                    if isinstance(label, ctk.CTkLabel) and "Active Machines" in str(label.cget("text")):
                                        # Find the value label (next sibling)
                                        for sibling in kpi_child.winfo_children():
                                            if isinstance(sibling, ctk.CTkLabel) and sibling != label:
                                                sibling.configure(text=f"{active}/{total}")
                                                break
