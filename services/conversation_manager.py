from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Message:
    role: str  # "system", "user", "assistant", "function"
    content: str
    name: Optional[str] = None  # For function calls


class ConversationManager:
    def __init__(self, max_history: int = 50):
        self.conversations: Dict[int, List[Message]] = {}
        self.max_history = max_history

    def add_message(self, user_id: int, role: str, content: str, name: Optional[str] = None):
        """Add a message to the user's conversation history."""
        if user_id not in self.conversations:
            self.conversations[user_id] = []
        
        message = Message(role=role, content=content, name=name)
        self.conversations[user_id].append(message)
        
        # Trim history if it exceeds max_history
        if len(self.conversations[user_id]) > self.max_history:
            # Keep system message and recent messages
            system_messages = [msg for msg in self.conversations[user_id] if msg.role == "system"]
            other_messages = [msg for msg in self.conversations[user_id] if msg.role != "system"]
            
            # Keep the last (max_history - len(system_messages)) messages
            keep_count = self.max_history - len(system_messages)
            if keep_count > 0:
                self.conversations[user_id] = system_messages + other_messages[-keep_count:]
            else:
                self.conversations[user_id] = system_messages

    def get_conversation(self, user_id: int) -> List[Message]:
        """Get the conversation history for a user."""
        return self.conversations.get(user_id, [])

    def get_openai_messages(self, user_id: int) -> List[Dict[str, str]]:
        """Get conversation history formatted for OpenAI API."""
        conversation = self.get_conversation(user_id)
        messages = []
        
        for msg in conversation:
            message_dict = {
                "role": msg.role,
                "content": msg.content
            }
            if msg.name:
                message_dict["name"] = msg.name
            messages.append(message_dict)
        
        return messages

    def clear_conversation(self, user_id: int):
        """Clear the conversation history for a user."""
        if user_id in self.conversations:
            del self.conversations[user_id]

    def set_system_message(self, user_id: int, content: str):
        """Set or update the system message for a user."""
        if user_id not in self.conversations:
            self.conversations[user_id] = []
        
        # Remove existing system messages
        self.conversations[user_id] = [
            msg for msg in self.conversations[user_id] if msg.role != "system"
        ]
        
        # Add new system message at the beginning
        system_message = Message(role="system", content=content)
        self.conversations[user_id].insert(0, system_message)

    def get_user_count(self) -> int:
        """Get the number of active users with conversations."""
        return len(self.conversations)

    def get_total_messages(self) -> int:
        """Get the total number of messages across all conversations."""
        return sum(len(conv) for conv in self.conversations.values())
