#!/usr/bin/env python3
"""
Simple script to run the AI Sales Telegram Bot.
This script activates the virtual environment and starts the bot.
"""

import subprocess
import sys
import os
from pathlib import Path


def main():
    """Run the bot with proper environment setup."""
    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Virtual environment not detected. Please activate your virtual environment first:")
        print("   .venv/Scripts/activate  # On Windows")
        print("   source .venv/bin/activate  # On Linux/Mac")
        print("\nOr run: python -m venv .venv && .venv/Scripts/activate")
        sys.exit(1)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please copy env.example to .env and configure your settings:")
        print("   cp env.example .env")
        print("   # Then edit .env with your API keys")
        sys.exit(1)
    
    # Check if required environment variables are set
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['TELEGRAM_BOT_TOKEN', 'OPENAI_API_KEY']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set them in your .env file")
        sys.exit(1)
    
    print("🚀 Starting AI Sales Telegram Bot...")
    print(f"📡 Backend URL: {os.getenv('BACKEND_URL', 'http://localhost:8000')}")
    print(f"🤖 OpenAI Model: {os.getenv('OPENAI_MODEL', 'gpt-4o')}")
    print("Press Ctrl+C to stop the bot")
    print("-" * 50)
    
    try:
        # Run the bot
        subprocess.run([sys.executable, '-m', 'bot.main'], check=True)
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running bot: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
