"""
ML Model visualization page for the desktop GUI.
Shows model training, performance, and real-time predictions.
"""

import sys
import customtkinter as ctk
from typing import Dict, Any
from pathlib import Path
from shared.logger import get_logger

logger = get_logger(__name__)


class MLPage(ctk.CTkFrame):
    """ML model visualization page."""
    
    def __init__(self, parent, app_controller, theme_manager=None):
        """
        Initialize ML page.
        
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
        self._load_model_info()
    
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
        """Setup the ML visualization UI."""
        self.configure(fg_color="transparent")
        
        # Get theme colors
        is_dark = self.theme_manager.is_dark_mode()
        text_primary = "#cdd6f4" if is_dark else "#4c4f69"
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        border_color = "#313244" if is_dark else "#dce0e8"
        inner_bg = "#121418" if is_dark else "#f2f4f8"
        button_bg = "#D0F235" if is_dark else "#00A651"
        button_hover = "#E0F345" if is_dark else "#00B761"
        button_secondary_bg = "#2C303B" if is_dark else "#e6e9ef"
        button_secondary_hover = "#3C404B" if is_dark else "#d5d5d7"
        button_text = "#FFFFFF" if is_dark else "#4c4f69"
        
        # Title with generative icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        # Add generative icon to title using theme manager
        if self.theme_manager:
            try:
                icon_img = self.theme_manager.load_icon("generative.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=icon_img, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load generative icon: {e}")
        else:
            # Fallback without theme manager
            try:
                from PIL import Image
                icon_path = self._get_resource_path("assets/images/generative.png")
                if icon_path and icon_path.exists():
                    icon_image = Image.open(icon_path)
                    icon_image = icon_image.resize((48, 48), Image.Resampling.LANCZOS)
                    icon_photo = ctk.CTkImage(icon_image, size=(48, 48))
                    icon_label = ctk.CTkLabel(title_frame, image=icon_photo, text="")
                    icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load generative icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Machine Learning Models",
            font=("Roboto", 24, "bold"),
            text_color=text_primary
        )
        title_label.pack(side="left")
        
        # Model status cards
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Anomaly Detection Card
        anomaly_card = self._create_model_card(
            cards_frame,
            "Anomaly Detection",
            "Isolation Forest",
            "Detects unusual sensor patterns",
            "#00FF88"
        )
        anomaly_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # RUL Prediction Card
        rul_card = self._create_model_card(
            cards_frame,
            "RUL Prediction",
            "XGBoost Regressor",
            "Predicts remaining useful life",
            "#D0F235"
        )
        rul_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # Failure Classification Card
        failure_card = self._create_model_card(
            cards_frame,
            "Failure Classification",
            "Random Forest",
            "Predicts failure probability",
            "#FF6B00"
        )
        failure_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # Training section
        training_frame = ctk.CTkFrame(
            self,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=border_color
        )
        training_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Training section header with training.png icon
        training_header_frame = ctk.CTkFrame(training_frame, fg_color="transparent")
        training_header_frame.pack(pady=(15, 10))
        
        if self.theme_manager:
            try:
                training_icon = self.theme_manager.load_icon("training.png", size=(32, 32))
                icon_label = ctk.CTkLabel(training_header_frame, image=training_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load training icon: {e}")
        
        training_title = ctk.CTkLabel(
            training_header_frame,
            text="Model Training",
            font=("Roboto", 18, "bold"),
            text_color=text_primary
        )
        training_title.pack(side="left")
        
        # Training info
        training_info = ctk.CTkTextbox(
            training_frame,
            fg_color=inner_bg,
            text_color=text_primary,
            font=("Roboto", 10),
            height=150
        )
        training_info.pack(fill="x", padx=15, pady=(0, 15))
        training_info.insert("1.0", self._get_training_info())
        training_info.configure(state="disabled")
        
        # Train button with training icon
        if self.theme_manager:
            try:
                train_icon = self.theme_manager.load_icon("training.png", size=(20, 20))
                train_btn = ctk.CTkButton(
                    training_frame,
                    text=" Train Models",
                    image=train_icon,
                    fg_color=button_bg,
                    hover_color=button_hover,
                    text_color="#0F1115",
                    font=("Roboto", 12, "bold"),
                    height=40,
                    corner_radius=8,
                    command=self._train_models
                )
            except Exception as e:
                logger.warning(f"Could not load training icon: {e}")
                train_btn = ctk.CTkButton(
                    training_frame,
                    text="🔄 Train Models",
                    fg_color=button_bg,
                    hover_color=button_hover,
                    text_color="#0F1115",
                    font=("Roboto", 12, "bold"),
                    height=40,
                    corner_radius=8,
                    command=self._train_models
                )
        else:
            train_btn = ctk.CTkButton(
                training_frame,
                text="🔄 Train Models",
                fg_color=button_bg,
                hover_color=button_hover,
                text_color="#0F1115",
                font=("Roboto", 12, "bold"),
                height=40,
                corner_radius=8,
                command=self._train_models
            )
        train_btn.pack(pady=(0, 15))
        
        # Real-time predictions section
        predictions_frame = ctk.CTkFrame(
            self,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=border_color
        )
        predictions_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Predictions section header with predictions.png icon
        pred_header_frame = ctk.CTkFrame(predictions_frame, fg_color="transparent")
        pred_header_frame.pack(pady=(15, 10))
        
        if self.theme_manager:
            try:
                pred_icon = self.theme_manager.load_icon("predictions.png", size=(32, 32))
                icon_label = ctk.CTkLabel(pred_header_frame, image=pred_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load predictions icon: {e}")
        
        pred_title = ctk.CTkLabel(
            pred_header_frame,
            text="Real-time Predictions",
            font=("Roboto", 18, "bold"),
            text_color=text_primary
        )
        pred_title.pack(side="left")
        
        # Predictions display
        self.pred_display = ctk.CTkTextbox(
            predictions_frame,
            fg_color=inner_bg,
            text_color=text_primary,
            font=("Roboto", 10)
        )
        self.pred_display.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.pred_display.insert("1.0", "Click 'Run Prediction' to see real-time ML predictions...")
        self.pred_display.configure(state="disabled")
        
        # Run prediction button with predictions icon
        if self.theme_manager:
            try:
                pred_icon = self.theme_manager.load_icon("predictions.png", size=(20, 20))
                pred_btn = ctk.CTkButton(
                    predictions_frame,
                    text=" Run Prediction",
                    image=pred_icon,
                    fg_color=button_secondary_bg,
                    hover_color=button_secondary_hover,
                    text_color=button_text,
                    font=("Roboto", 12),
                    height=40,
                    corner_radius=8,
                    command=self._run_prediction
                )
            except Exception as e:
                logger.warning(f"Could not load predictions icon: {e}")
                pred_btn = ctk.CTkButton(
                    predictions_frame,
                    text="🎯 Run Prediction",
                    fg_color=button_secondary_bg,
                    hover_color=button_secondary_hover,
                    text_color=button_text,
                    font=("Roboto", 12),
                    height=40,
                    corner_radius=8,
                    command=self._run_prediction
                )
        else:
            pred_btn = ctk.CTkButton(
                predictions_frame,
                text="🎯 Run Prediction",
                fg_color=button_secondary_bg,
                hover_color=button_secondary_hover,
                text_color=button_text,
                font=("Roboto", 12),
                height=40,
                corner_radius=8,
                command=self._run_prediction
            )
        pred_btn.pack(pady=(0, 15))
    
    def _create_model_card(self, parent, title: str, model: str, description: str, color: str) -> ctk.CTkFrame:
        """Create a model status card."""
        is_dark = self.theme_manager.is_dark_mode()
        card_bg = "#1e1e2e" if is_dark else "#ffffff"
        
        card = ctk.CTkFrame(
            parent,
            fg_color=card_bg,
            corner_radius=12,
            border_width=1,
            border_color=color
        )
        
        # Icon
        icon_label = ctk.CTkLabel(
            card,
            text="🧠",
            font=("Roboto", 32)
        )
        icon_label.pack(pady=(15, 5))
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Roboto", 14, "bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(pady=(0, 5))
        
        # Model name
        model_label = ctk.CTkLabel(
            card,
            text=model,
            font=("Roboto", 11),
            text_color=color
        )
        model_label.pack(pady=(0, 5))
        
        # Description
        desc_label = ctk.CTkLabel(
            card,
            text=description,
            font=("Roboto", 9),
            text_color="#8A909D",
            wraplength=150
        )
        desc_label.pack(pady=(0, 15))
        
        return card
    
    def _get_training_info(self) -> str:
        """Get training information."""
        return """Model Training Process:

1. Data Collection:
   - Sensor readings from machines
   - Vibration, temperature, pressure data
   - Historical maintenance records

2. Feature Engineering:
   - Time-based features (hour, day, month)
   - Rolling statistics (mean, std, min, max)
   - Lag features for temporal patterns
   - Statistical features (skewness, kurtosis)

3. Model Training:
   - Anomaly Detection: Isolation Forest
     * Unsupervised learning
     * Detects outliers in sensor data
     * Contamination rate: 5%
   
   - RUL Prediction: XGBoost Regressor
     * Supervised learning
     * Predicts remaining useful life
     * Features: sensor readings + time features
   
   - Failure Classification: Random Forest
     * Binary classification
     * Predicts failure probability
     * Ensemble of decision trees

4. Model Evaluation:
   - Accuracy metrics (MSE, R2, F1)
   - Cross-validation
   - Feature importance analysis

5. Model Deployment:
   - Saved to ml_pipeline/models/
   - Loaded for real-time predictions
   - Continuous monitoring"""
    
    def _load_model_info(self):
        """Load model information."""
        try:
            from ml_pipeline.predictor import MLPredictor
            predictor = MLPredictor()
            predictor.load_all_models()
            
            model_info = predictor.get_model_info()
            logger.info(f"Model info loaded: {model_info}")
        except Exception as e:
            logger.error(f"Error loading model info: {e}")
    
    def _train_models(self):
        """Train ML models."""
        try:
            print("DEBUG: Train Models button clicked")
            import pandas as pd
            import numpy as np
            from ml_pipeline.trainer import ModelTrainer
            from datetime import datetime, timedelta
            
            # Get sensor data
            machines = self.app_controller.get_machines()
            if not machines:
                self._show_error("No machines found. Cannot train models.")
                return
            
            # Collect training data
            all_data = []
            for machine in machines[:2]:  # Train on first 2 machines
                readings = self.app_controller.get_sensor_readings(machine["machine_id"], limit=500)
                all_data.extend(readings)
            
            if not all_data:
                self._show_error("No sensor data found. Cannot train models.")
                return
            
            # Convert to DataFrame
            df = pd.DataFrame(all_data)
            sensor_columns = ["vibration_hz", "temperature_c", "pressure_bar"]
            
            # Initialize trainer
            trainer = ModelTrainer()
            
            # Train models
            self._update_training_display("Training Anomaly Detection Model...")
            anomaly_model, anomaly_metrics = trainer.train_anomaly_detector(
                df, sensor_columns, model_type='isolation_forest', save_model=True
            )
            
            self._update_training_display(f"Anomaly Detection trained: {anomaly_metrics['anomaly_count']} anomalies found")
            
            # Try XGBoost with fallback
            self._update_training_display("Training RUL Prediction Model...")
            try:
                rul_model, rul_metrics = trainer.train_rul_predictor(
                    df, sensor_columns, model_type='xgboost', save_model=True
                )
                self._update_training_display(f"RUL Prediction trained: R2 = {rul_metrics['r2']:.3f}")
            except Exception as xgb_error:
                logger.warning(f"XGBoost training failed, falling back to Random Forest: {xgb_error}")
                self._update_training_display("XGBoost not available, using Random Forest for RUL...")
                rul_model, rul_metrics = trainer.train_rul_predictor(
                    df, sensor_columns, model_type='random_forest', save_model=True
                )
                self._update_training_display(f"RUL Prediction trained (Random Forest): R2 = {rul_metrics['r2']:.3f}")
            
            self._update_training_display("Training Failure Classification Model...")
            failure_model, failure_metrics = trainer.train_failure_classifier(
                df, sensor_columns, model_type='random_forest', save_model=True
            )
            
            self._update_training_display(f"Failure Classification trained: Accuracy = {failure_metrics.get('accuracy', 'N/A')}")
            
            self._update_training_display("\n✅ All models trained successfully!")
            
        except Exception as e:
            logger.error(f"Error training models: {e}")
            self._show_error(f"Training failed: {str(e)}")
    
    def _run_prediction(self):
        """Run real-time prediction."""
        try:
            print("DEBUG: Run Prediction button clicked")
            import pandas as pd
            from ml_pipeline.predictor import MLPredictor
            
            # Get latest sensor data
            machines = self.app_controller.get_machines()
            if not machines:
                self._show_error("No machines found.")
                return
            
            # Get latest reading from first machine
            readings = self.app_controller.get_sensor_readings(machines[0]["machine_id"], limit=1)
            if not readings:
                self._show_error("No sensor readings found.")
                return
            
            reading = readings[0]
            
            # Initialize predictor
            predictor = MLPredictor()
            predictor.load_all_models()
            
            # Run predictions
            df = pd.DataFrame([reading])
            sensor_columns = ["vibration_hz", "temperature_c", "pressure_bar"]
            
            result = predictor.predict_batch(df, sensor_columns)
            
            # Display results
            output = f"""Real-time Prediction Results:

Machine: {machines[0]['name']} ({machines[0]['machine_id']})

Sensor Readings:
- Vibration: {reading.get('vibration_hz', 'N/A')} Hz
- Temperature: {reading.get('temperature_c', 'N/A')} °C
- Pressure: {reading.get('pressure_bar', 'N/A')} bar

ML Predictions:
- Anomaly Score: {result.iloc[0].get('anomaly_score', 'N/A'):.3f}
- Is Anomaly: {'YES' if result.iloc[0].get('is_anomaly', 0) == 1 else 'NO'}
- Predicted RUL: {result.iloc[0].get('predicted_rul', 'N/A'):.1f} hours
- Failure Probability: {result.iloc[0].get('failure_probability', 'N/A'):.3f}

Conclusion:
"""
            if result.iloc[0].get('is_anomaly', 0) == 1:
                output += "⚠️ ANOMALY DETECTED! Machine may need attention.\n"
                output += f"   Estimated RUL: {result.iloc[0].get('predicted_rul', 0):.1f} hours\n"
                output += "   Recommend: Schedule maintenance check."
            else:
                output += "✅ Machine operating normally.\n"
                output += f"   Estimated RUL: {result.iloc[0].get('predicted_rul', 100):.1f} hours\n"
                output += "   No immediate action required."
            
            self.pred_display.configure(state="normal")
            self.pred_display.delete("1.0", "end")
            self.pred_display.insert("1.0", output)
            self.pred_display.configure(state="disabled")
            
        except Exception as e:
            logger.error(f"Error running prediction: {e}")
            self._show_error(f"Prediction failed: {str(e)}")
    
    def _update_training_display(self, message: str):
        """Update training display with new message."""
        # Find the training textbox and update it
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkTextbox):
                        child.configure(state="normal")
                        child.insert("end", f"\n{message}")
                        child.see("end")
                        child.configure(state="disabled")
                        return
    
    def _show_error(self, message: str):
        """Show error message."""
        import tkinter.messagebox as messagebox
        messagebox.showerror("Error", message)
