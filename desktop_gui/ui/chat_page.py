"""
Chat page for the desktop GUI.
AI agent chat interface.
"""

import customtkinter as ctk
from shared.logger import get_logger

logger = get_logger(__name__)


class ChatPage(ctk.CTkFrame):
    """Chat page for AI agent interaction."""
    
    def __init__(self, parent, app_controller, theme_manager=None):
        """
        Initialize chat page.
        
        Args:
            parent: Parent widget
            app_controller: Application controller
            theme_manager: Theme manager (optional)
        """
        super().__init__(parent)
        self.app_controller = app_controller
        self.theme_manager = theme_manager
        
        self._setup_ui()
        self._load_chat_history()
    
    def _setup_ui(self):
        """Setup the chat UI."""
        self.configure(fg_color="transparent")
        
        # Title with chat-ai icon
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(0, 20))
        
        if self.theme_manager:
            try:
                chat_icon = self.theme_manager.load_icon("chat-ai.png", size=(48, 48))
                icon_label = ctk.CTkLabel(title_frame, image=chat_icon, text="")
                icon_label.pack(side="left", padx=(0, 10))
            except Exception as e:
                logger.warning(f"Could not load chat-ai icon: {e}")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="AI Assistant",
            font=("Roboto", 24, "bold"),
            text_color="#FFFFFF" if self.theme_manager and self.theme_manager.is_dark_mode() else "#4c4f69" if self.theme_manager else "#FFFFFF"
        )
        title_label.pack(side="left")
        
        # Chat display
        self.chat_display = ctk.CTkTextbox(
            self,
            fg_color="#121418",
            text_color="#FFFFFF",
            font=("Roboto", 11)
        )
        self.chat_display.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.chat_display.configure(state="disabled")
        
        # Input frame
        input_frame = ctk.CTkFrame(self, fg_color="#1B1E24", corner_radius=8)
        input_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.message_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Type your message...",
            fg_color="#21252D",
            border_color="#2C303B",
            text_color="#FFFFFF",
            placeholder_text_color="#4A505A"
        )
        self.message_entry.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        self.message_entry.bind("<Return>", lambda e: self._send_message())
        
        send_btn = ctk.CTkButton(
            input_frame,
            text="Send",
            fg_color="#D0F235",
            hover_color="#E0F345",
            text_color="#0F1115",
            width=80,
            height=35,
            corner_radius=8,
            command=self._send_message
        )
        send_btn.pack(side="right", padx=10, pady=10)
        
        # Clear history button
        clear_btn = ctk.CTkButton(
            self,
            text="Clear History",
            fg_color="#2C303B",
            hover_color="#3C404B",
            text_color="#FFFFFF",
            height=35,
            corner_radius=8,
            command=self._clear_history
        )
        clear_btn.pack(pady=(0, 10))
    
    def _load_chat_history(self):
        """Load chat history."""
        history = self.app_controller.get_chat_history()
        
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        
        for chat in reversed(history):
            self._add_message("You", chat["user_message"])
            if chat["agent_response"]:
                self._add_message("Agent", chat["agent_response"])
            self.chat_display.insert("end", "\n")
        
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")
    
    def _add_message(self, sender: str, message: str):
        """Add a message to the chat display."""
        self.chat_display.insert("end", f"{sender}: ", ("bold",))
        self.chat_display.insert("end", f"{message}\n")
    
    def _send_message(self):
        """Send a message to the agent."""
        print("DEBUG: Send Message button clicked")
        message = self.message_entry.get().strip()
        if not message:
            return
        
        self.message_entry.delete(0, "end")
        
        # Add user message to display
        self.chat_display.configure(state="normal")
        self._add_message("You", message)
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")
        
        # Send to agent
        result = self.app_controller.send_agent_message(message)
        
        if result.get("success"):
            response = result.get("agent_response", "No response")
            self.chat_display.configure(state="normal")
            self._add_message("Agent", response)
            self.chat_display.configure(state="disabled")
        else:
            self.chat_display.configure(state="normal")
            self._add_message("System", f"Error: {result.get('error', 'Unknown error')}")
            self.chat_display.configure(state="disabled")
        
        self.chat_display.see("end")
    
    def _clear_history(self):
        print("DEBUG: Clear History button clicked")
        """Clear chat history."""
        from engine.agent_interface import AgentInterface
        agent = AgentInterface(self.app_controller.db_manager)
        user_id = self.app_controller.current_user["user_id"] if self.app_controller.current_user else None
        if user_id:
            agent.clear_chat_history(user_id)
            self.chat_display.configure(state="normal")
            self.chat_display.delete("1.0", "end")
            self.chat_display.configure(state="disabled")
