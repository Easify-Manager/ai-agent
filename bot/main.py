import asyncio
import logging
import signal
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from bot.config import Config
from bot.handlers import BotHandlers


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, config: Config):
        self.config = config
        self.bot = Bot(
            token=config.telegram_bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
        )
        self.dp = Dispatcher()
        self.handlers = BotHandlers(config)
        self._setup_handlers()

    def _setup_handlers(self):
        """Setup bot handlers."""
        self.dp.include_router(self.handlers.get_router())

    async def start(self):
        """Start the bot."""
        try:
            logger.info("Starting AI Sales Telegram Bot...")
            logger.info(f"Backend URL: {self.config.backend_url}")
            logger.info(f"OpenAI Model: {self.config.openai_model}")
            
            # Start polling
            await self.dp.start_polling(self.bot)
            
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            raise

    async def stop(self):
        """Stop the bot gracefully."""
        logger.info("Stopping bot...")
        await self.bot.session.close()


async def main():
    """Main function to run the bot."""
    try:
        # Load configuration
        config = Config.from_env()
        config.validate()
        
        # Create and start bot
        bot = TelegramBot(config)
        
        # Setup signal handlers for graceful shutdown
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, shutting down...")
            asyncio.create_task(bot.stop())
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start the bot
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
        sys.exit(1)
