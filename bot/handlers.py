import asyncio
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.ai_agent import AIAgent
from bot.config import Config


class BotStates(StatesGroup):
    waiting_for_message = State()


class BotHandlers:
    def __init__(self, config: Config):
        self.config = config
        self.ai_agent = AIAgent(
            openai_api_key=config.openai_api_key,
            model=config.openai_model,
            backend_url=config.backend_url
        )
        self.router = Router()
        self._register_handlers()

    def _register_handlers(self):
        """Register all bot handlers."""
        self.router.message.register(self.start_command, Command("start"))
        self.router.message.register(self.help_command, Command("help"))
        self.router.message.register(self.clear_command, Command("clear"))
        self.router.message.register(self.handle_message, F.text)

    async def start_command(self, message: Message):
        """Handle /start command."""
        welcome_text = """🤖 Welcome to our AI Sales Assistant!

I'm here to help you find and purchase products from our store. I can:

🔍 **Search products** - Find items by name, description, or price range
💰 **Show product details** - Get information about prices, availability, and descriptions
🛒 **Help you buy** - Assist with creating orders and sales

Just type what you're looking for, and I'll help you find it!

Use /help to see more commands or /clear to start a fresh conversation."""
        
        await message.answer(welcome_text)
        
        # Set system message for this user
        self.ai_agent.conversation_manager.set_system_message(
            message.from_user.id,
            self.ai_agent._get_system_prompt()
        )

    async def help_command(self, message: Message):
        """Handle /help command."""
        help_text = """📚 **Available Commands:**

/start - Welcome message and introduction
/help - Show this help message
/clear - Clear conversation history and start fresh

💬 **How to use:**
Just type naturally! For example:
- "I'm looking for laptops under $1000"
- "Show me all products with 'phone' in the name"
- "I want to buy product ID abc123, quantity 2"
- "What products do you have available?"

🤖 **What I can do:**
- Search through our product catalog
- Filter products by price range
- Show detailed product information
- Help you create sales orders
- Answer questions about products

Feel free to ask me anything about our products!"""
        
        await message.answer(help_text)

    async def clear_command(self, message: Message):
        """Handle /clear command."""
        self.ai_agent.clear_conversation(message.from_user.id)
        await message.answer("✅ Conversation history cleared! We can start fresh now. What can I help you find today?")

    async def handle_message(self, message: Message):
        """Handle regular text messages."""
        if not message.text:
            return
        
        # Show typing indicator
        await message.bot.send_chat_action(message.chat.id, "typing")
        
        try:
            # Process message with AI agent
            response = await self.ai_agent.process_message(
                message.from_user.id,
                message.text
            )
            
            # Send response back to user
            await message.answer(response)
            
        except Exception as e:
            error_message = f"I apologize, but I encountered an error: {str(e)}. Please try again or use /clear to start fresh."
            await message.answer(error_message)

    def get_router(self) -> Router:
        """Get the router with all handlers."""
        return self.router
