"""
Data Management & Diagnostic Export page for the desktop GUI.
Provides data import/export and diagnostic report generation.
"""

import sys
import customtkinter as ctk
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
from shared.logger import get_logger

logger = get_logger(__name__)


class DataDiagnosticsPage(ctk.CTkFrame):
    """Data Management & Diagnostic Export page."""
    
    def __init__(self, parent, app_controller, theme_manager=None):
        """
        Initialize data diagnostics page.
        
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
        """Get the absolute path to a resource file."""
        try:
            if getattr(sys, 'frozen', False):
                base_path = Path(sys._MEIPASS)
            else:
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
        """Setup the data diagnostics UI."""
        self.configure(fg_color="transparent")
        
        # Use pre-initialized theme colors
        # Theme colors are available as self.text_primary, self.card_bg, etc.
        
        # Title with database icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        if self.theme_manager:
            try:
                db_icon = self.theme_manager.load_icon("database.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=db_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load database icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Data & Diagnostics",
            font=("Roboto", 24, "bold"),
            text_color=self.text_primary
        )
        title_label.pack(side="left")
        
        # Tabview for different sections
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=self.card_bg,
            segmented_button_fg_color=self.button_bg,
            segmented_button_selected_color=self.button_selected,
            segmented_button_selected_hover_color=self.button_hover,
            segmented_button_unselected_color=self.card_bg,
            segmented_button_unselected_hover_color=self.button_bg
        )
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Create tabs
        self.tabview.add("Export Data")
        self.tabview.add("Import Data")
        self.tabview.add("Diagnostic Report")
        
        # Setup each tab
        self._setup_export_tab()
        self._setup_import_tab()
        self._setup_report_tab()
    
    def _setup_export_tab(self):
        """Setup the data export tab."""
        export_tab = self.tabview.tab("Export Data")
        
        # Header
        header_frame = ctk.CTkFrame(export_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="Export Telemetry & Machine Data",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Filters frame
        filters_frame = ctk.CTkFrame(
            export_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        filters_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        # Date range
        ctk.CTkLabel(
            filters_frame,
            text="Date Range:",
            font=("Roboto", 12),
            text_color="#8A909D"
        ).pack(side="left", padx=(15, 5), pady=10)
        
        self.date_range_var = ctk.StringVar(value="Last 7 Days")
        date_range_options = ["Last 24 Hours", "Last 7 Days", "Last 30 Days", "Last 90 Days", "Custom"]
        date_range_menu = ctk.CTkOptionMenu(
            filters_frame,
            values=date_range_options,
            variable=self.date_range_var,
            width=150
        )
        date_range_menu.pack(side="left", padx=5, pady=10)
        
        # Machine filter
        ctk.CTkLabel(
            filters_frame,
            text="Machine:",
            font=("Roboto", 12),
            text_color="#8A909D"
        ).pack(side="left", padx=(20, 5), pady=10)
        
        self.machine_var = ctk.StringVar(value="All Machines")
        machine_menu = ctk.CTkOptionMenu(
            filters_frame,
            values=["All Machines"],
            variable=self.machine_var,
            width=150
        )
        machine_menu.pack(side="left", padx=5, pady=10)
        
        # Load machines
        self._load_machines(machine_menu)
        
        # Export options
        options_frame = ctk.CTkFrame(
            export_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        options_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        ctk.CTkLabel(
            options_frame,
            text="Export Format:",
            font=("Roboto", 12),
            text_color="#8A909D"
        ).pack(side="left", padx=(15, 5), pady=10)
        
        self.export_format_var = ctk.StringVar(value="CSV")
        format_options = ["CSV", "JSON", "Excel (XLSX)"]
        format_menu = ctk.CTkOptionMenu(
            options_frame,
            values=format_options,
            variable=self.export_format_var,
            width=150
        )
        format_menu.pack(side="left", padx=5, pady=10)
        
        # Export button
        export_btn = ctk.CTkButton(
            options_frame,
            text="Export Data",
            command=self._export_data,
            fg_color=self.button_selected,
            hover_color=self.button_hover,
            text_color="#0F1115",
            width=150
        )
        export_btn.pack(side="right", padx=15, pady=10)
    
    def _setup_import_tab(self):
        """Setup the data import tab."""
        import_tab = self.tabview.tab("Import Data")
        
        # Header
        header_frame = ctk.CTkFrame(import_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="Import External Data",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # File selection
        file_frame = ctk.CTkFrame(
            import_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        file_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        ctk.CTkLabel(
            file_frame,
            text="Select File (CSV/JSON):",
            font=("Roboto", 12),
            text_color="#8A909D"
        ).pack(side="left", padx=(15, 5), pady=10)
        
        self.file_path_var = ctk.StringVar()
        file_entry = ctk.CTkEntry(
            file_frame,
            textvariable=self.file_path_var,
            width=400,
            placeholder_text="No file selected"
        )
        file_entry.pack(side="left", padx=5, pady=10)
        
        browse_btn = ctk.CTkButton(
            file_frame,
            text="Browse",
            command=self._browse_file,
            width=100
        )
        browse_btn.pack(side="left", padx=5, pady=10)
        
        # Import button
        import_btn = ctk.CTkButton(
            file_frame,
            text="Import Data",
            command=self._import_data,
            fg_color=self.button_selected,
            hover_color=self.button_hover,
            text_color="#0F1115",
            width=150
        )
        import_btn.pack(side="right", padx=15, pady=10)
        
        # Import status
        self.import_status = ctk.CTkLabel(
            import_tab,
            text="",
            font=("Roboto", 11),
            text_color="#8A909D"
        )
        self.import_status.pack(pady=10)
    
    def _setup_report_tab(self):
        """Setup the diagnostic report tab."""
        report_tab = self.tabview.tab("Diagnostic Report")
        
        # Header
        header_frame = ctk.CTkFrame(report_tab, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame,
            text="Generate Full Diagnostic Report",
            font=("Roboto", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")
        
        # Report options
        options_frame = ctk.CTkFrame(
            report_tab,
            fg_color=self.inner_bg,
            corner_radius=8
        )
        options_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        # Report format
        ctk.CTkLabel(
            options_frame,
            text="Format:",
            font=("Roboto", 12),
            text_color="#8A909D"
        ).pack(side="left", padx=(15, 5), pady=10)
        
        self.report_format_var = ctk.StringVar(value="HTML")
        format_options = ["HTML", "PDF"]
        format_menu = ctk.CTkOptionMenu(
            options_frame,
            values=format_options,
            variable=self.report_format_var,
            width=100
        )
        format_menu.pack(side="left", padx=5, pady=10)
        
        # Include options
        self.include_anomalies = ctk.BooleanVar(value=True)
        self.include_rul = ctk.BooleanVar(value=True)
        self.include_maintenance = ctk.BooleanVar(value=True)
        
        ctk.CTkCheckBox(
            options_frame,
            text="Anomalies",
            variable=self.include_anomalies,
            text_color="#FFFFFF"
        ).pack(side="left", padx=(20, 10), pady=10)
        
        ctk.CTkCheckBox(
            options_frame,
            text="RUL Predictions",
            variable=self.include_rul,
            text_color="#FFFFFF"
        ).pack(side="left", padx=10, pady=10)
        
        ctk.CTkCheckBox(
            options_frame,
            text="Maintenance Logs",
            variable=self.include_maintenance,
            text_color="#FFFFFF"
        ).pack(side="left", padx=10, pady=10)
        
        # Generate button
        generate_btn = ctk.CTkButton(
            options_frame,
            text="Generate Report",
            command=self._generate_report,
            fg_color=self.button_selected,
            hover_color=self.button_hover,
            text_color="#0F1115",
            width=150
        )
        generate_btn.pack(side="right", padx=15, pady=10)
        
        # Report status
        self.report_status = ctk.CTkLabel(
            report_tab,
            text="",
            font=("Roboto", 11),
            text_color="#8A909D"
        )
        self.report_status.pack(pady=10)
    
    def _load_machines(self, menu):
        """Load machine list from database."""
        try:
            db_manager = self.app_controller.db_manager
            with db_manager.get_session() as session:
                from database.models import Machine
                machines = session.query(Machine).all()
                machine_names = ["All Machines"] + [m.name for m in machines]
                menu.configure(values=machine_names)
        except Exception as e:
            logger.error(f"Error loading machines: {e}")
    
    def _get_date_range(self):
        """Get date range based on selection."""
        selection = self.date_range_var.get()
        end_date = datetime.now()
        
        if selection == "Last 24 Hours":
            start_date = end_date - timedelta(hours=24)
        elif selection == "Last 7 Days":
            start_date = end_date - timedelta(days=7)
        elif selection == "Last 30 Days":
            start_date = end_date - timedelta(days=30)
        elif selection == "Last 90 Days":
            start_date = end_date - timedelta(days=90)
        else:  # Custom
            start_date = end_date - timedelta(days=30)  # Default to 30 days
        
        return start_date, end_date
    
    def _export_data(self):
        """Export data to selected format."""
        try:
            from tkinter import filedialog
            import tkinter as tk
            
            # Get date range and machine filter
            start_date, end_date = self._get_date_range()
            machine_filter = self.machine_var.get()
            export_format = self.export_format_var.get()
            
            # Get data from database
            db_manager = self.app_controller.db_manager
            with db_manager.get_session() as session:
                from database.models import SensorTelemetry, Machine
                
                query = session.query(SensorTelemetry).filter(
                    SensorTelemetry.timestamp >= start_date,
                    SensorTelemetry.timestamp <= end_date
                )
                
                if machine_filter != "All Machines":
                    machine = session.query(Machine).filter_by(name=machine_filter).first()
                    if machine:
                        query = query.filter(SensorTelemetry.machine_id == machine.machine_id)
                
                data = query.all()
                
                if not data:
                    self.import_status.configure(text="No data found for selected criteria", text_color="#FF6B00")
                    return
                
                # Convert to DataFrame
                df = pd.DataFrame([{
                    'machine_id': d.machine_id,
                    'timestamp': d.timestamp,
                    'vibration_hz': d.vibration_hz,
                    'temperature_c': d.temperature_c,
                    'pressure_bar': d.pressure_bar,
                    'anomaly_score': d.anomaly_score,
                    'predicted_rul_hours': d.predicted_rul_hours,
                    'is_anomaly': d.is_anomaly,
                    'data_source': d.data_source
                } for d in data])
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            machine_suffix = "_all" if machine_filter == "All Machines" else f"_{machine_filter.lower().replace(' ', '_')}"
            
            # Determine file extension and get save path
            if export_format == "CSV":
                default_ext = ".csv"
                filetypes = [("CSV files", "*.csv"), ("All files", "*.*")]
            elif export_format == "JSON":
                default_ext = ".json"
                filetypes = [("JSON files", "*.json"), ("All files", "*.*")]
            else:  # Excel
                default_ext = ".xlsx"
                filetypes = [("Excel files", "*.xlsx"), ("All files", "*.*")]
            
            # Create file dialog
            root = tk.Tk()
            root.withdraw()
            file_path = filedialog.asksaveasfilename(
                defaultextension=default_ext,
                filetypes=filetypes,
                initialfile=f"telemetry_export_{timestamp}{machine_suffix}{default_ext}"
            )
            root.destroy()
            
            if not file_path:
                return
            
            # Export based on format
            if export_format == "CSV":
                df.to_csv(file_path, index=False)
            elif export_format == "JSON":
                df.to_json(file_path, orient='records', indent=2)
            else:  # Excel
                df.to_excel(file_path, index=False, engine='openpyxl')
            
            self.import_status.configure(text=f"Data exported successfully to {Path(file_path).name}", text_color="#00FF88")
            logger.info(f"Data exported to {file_path}")
            
        except Exception as e:
            logger.error(f"Error exporting data: {e}")
            self.import_status.configure(text=f"Export failed: {str(e)}", text_color="#FF6B00")
    
    def _browse_file(self):
        """Browse for file to import."""
        try:
            from tkinter import filedialog
            import tkinter as tk
            
            root = tk.Tk()
            root.withdraw()
            file_path = filedialog.askopenfilename(
                filetypes=[("CSV files", "*.csv"), ("JSON files", "*.json"), ("All files", "*.*")]
            )
            root.destroy()
            
            if file_path:
                self.file_path_var.set(file_path)
        except Exception as e:
            logger.error(f"Error browsing file: {e}")
    
    def _import_data(self):
        """Import data from selected file."""
        try:
            file_path = self.file_path_var.get()
            if not file_path:
                self.import_status.configure(text="Please select a file first", text_color="#FF6B00")
                return
            
            # Read file based on extension
            path = Path(file_path)
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif path.suffix.lower() == '.json':
                df = pd.read_json(file_path)
            else:
                self.import_status.configure(text="Unsupported file format", text_color="#FF6B00")
                return
            
            # Validate and map columns
            required_columns = ['machine_id', 'timestamp']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                self.import_status.configure(text=f"Missing required columns: {', '.join(missing_columns)}", text_color="#FF6B00")
                return
            
            # Convert timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Import to database
            db_manager = self.app_controller.db_manager
            with db_manager.get_session() as session:
                from database.models import SensorTelemetry
                
                imported_count = 0
                for _, row in df.iterrows():
                    telemetry = SensorTelemetry(
                        machine_id=row['machine_id'],
                        timestamp=row['timestamp'],
                        vibration_hz=row.get('vibration_hz'),
                        temperature_c=row.get('temperature_c'),
                        pressure_bar=row.get('pressure_bar'),
                        anomaly_score=row.get('anomaly_score'),
                        predicted_rul_hours=row.get('predicted_rul_hours'),
                        is_anomaly=row.get('is_anomaly', False),
                        data_source='IMPORT'
                    )
                    session.add(telemetry)
                    imported_count += 1
                
                session.commit()
            
            self.import_status.configure(text=f"Successfully imported {imported_count} records", text_color="#00FF88")
            logger.info(f"Imported {imported_count} records from {file_path}")
            
        except Exception as e:
            logger.error(f"Error importing data: {e}")
            self.import_status.configure(text=f"Import failed: {str(e)}", text_color="#FF6B00")
    
    def _generate_report(self):
        """Generate diagnostic report."""
        try:
            print("DEBUG: Generate Report button clicked")
            from tkinter import filedialog
            import tkinter as tk
            
            report_format = self.report_format_var.get()
            
            # Collect report data
            db_manager = self.app_controller.db_manager
            with db_manager.get_session() as session:
                from database.models import Machine, SensorTelemetry, MaintenanceLog
                
                # System overview
                total_machines = session.query(Machine).count()
                operational_machines = session.query(Machine).filter_by(status='OPERATIONAL').count()
                
                # Recent anomalies
                recent_anomalies = session.query(SensorTelemetry).filter(
                    SensorTelemetry.is_anomaly == True,
                    SensorTelemetry.timestamp >= datetime.now() - timedelta(days=7)
                ).count()
                
                # RUL summary
                recent_readings = session.query(SensorTelemetry).filter(
                    SensorTelemetry.predicted_rul_hours.isnot(None),
                    SensorTelemetry.timestamp >= datetime.now() - timedelta(days=1)
                ).all()
                
                avg_rul = sum(r.predicted_rul_hours for r in recent_readings) / len(recent_readings) if recent_readings else 0
                
                # Maintenance logs
                recent_maintenance = session.query(MaintenanceLog).filter(
                    MaintenanceLog.log_date >= datetime.now() - timedelta(days=30)
                ).all()
            
            # Generate HTML report
            html_content = self._generate_html_report(
                total_machines, operational_machines, recent_anomalies,
                avg_rul, recent_maintenance
            )
            
            # Determine file extension
            if report_format == "HTML":
                default_ext = ".html"
                filetypes = [("HTML files", "*.html"), ("All files", "*.*")]
            else:  # PDF
                default_ext = ".pdf"
                filetypes = [("PDF files", "*.pdf"), ("All files", "*.*")]
            
            # Create file dialog
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            root = tk.Tk()
            root.withdraw()
            file_path = filedialog.asksaveasfilename(
                defaultextension=default_ext,
                filetypes=filetypes,
                initialfile=f"diagnostic_report_{timestamp}{default_ext}"
            )
            root.destroy()
            
            if not file_path:
                return
            
            if report_format == "HTML":
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
            else:  # PDF
                # Convert HTML to PDF using weasyprint or similar
                # For now, save as HTML and notify user
                with open(file_path.replace('.pdf', '.html'), 'w', encoding='utf-8') as f:
                    f.write(html_content)
                self.report_status.configure(text="PDF generation not available - saved as HTML instead", text_color="#FF6B00")
                return
            
            self.report_status.configure(text=f"Report generated successfully: {Path(file_path).name}", text_color="#00FF88")
            logger.info(f"Diagnostic report generated: {file_path}")
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            self.report_status.configure(text=f"Report generation failed: {str(e)}", text_color="#FF6B00")
    
    def _generate_html_report(self, total_machines, operational_machines, recent_anomalies, avg_rul, recent_maintenance):
        """Generate HTML report content."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Diagnostic Report - {timestamp}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 3px solid #00FF88; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; }}
        .summary {{ display: flex; gap: 20px; margin: 20px 0; }}
        .metric {{ flex: 1; background-color: #f9f9f9; padding: 20px; border-radius: 8px; text-align: center; }}
        .metric-value {{ font-size: 32px; font-weight: bold; color: #00FF88; }}
        .metric-label {{ color: #666; margin-top: 5px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background-color: #00FF88; color: #333; }}
        tr:hover {{ background-color: #f5f5f5; }}
        .status-ok {{ color: #00FF88; font-weight: bold; }}
        .status-warning {{ color: #FF6B00; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Industry 4.0 Predictive Maintenance - Diagnostic Report</h1>
        <p><strong>Generated:</strong> {timestamp}</p>
        
        <h2>System Overview</h2>
        <div class="summary">
            <div class="metric">
                <div class="metric-value">{total_machines}</div>
                <div class="metric-label">Total Machines</div>
            </div>
            <div class="metric">
                <div class="metric-value">{operational_machines}</div>
                <div class="metric-label">Operational</div>
            </div>
            <div class="metric">
                <div class="metric-value">{recent_anomalies}</div>
                <div class="metric-label">Anomalies (7 days)</div>
            </div>
            <div class="metric">
                <div class="metric-value">{avg_rul:.1f}</div>
                <div class="metric-label">Avg RUL (hours)</div>
            </div>
        </div>
"""
        
        if self.include_anomalies.get():
            html += """
        <h2>Recent Anomalies</h2>
        <table>
            <tr>
                <th>Machine ID</th>
                <th>Timestamp</th>
                <th>Anomaly Score</th>
                <th>Status</th>
            </tr>
            <tr>
                <td colspan="4">No anomaly data available for this report</td>
            </tr>
        </table>
"""
        
        if self.include_rul.get():
            html += """
        <h2>RUL Prediction Summary</h2>
        <table>
            <tr>
                <th>Machine ID</th>
                <th>Predicted RUL (hours)</th>
                <th>Health Status</th>
            </tr>
            <tr>
                <td colspan="3">No RUL prediction data available for this report</td>
            </tr>
        </table>
"""
        
        if self.include_maintenance.get() and recent_maintenance:
            html += """
        <h2>Recent Maintenance Logs</h2>
        <table>
            <tr>
                <th>Date</th>
                <th>Machine</th>
                <th>Action</th>
                <th>Technician</th>
            </tr>
"""
            for log in recent_maintenance[:10]:  # Last 10 entries
                html += f"""
            <tr>
                <td>{log.log_date.strftime('%Y-%m-%d %H:%M')}</td>
                <td>{log.machine_id}</td>
                <td>{log.action_taken or 'N/A'}</td>
                <td>{log.technician_name or 'N/A'}</td>
            </tr>
"""
            html += """
        </table>
"""
        
        html += """
    </div>
</body>
</html>
"""
        return html
