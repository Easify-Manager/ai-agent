#!/usr/bin/env python3
"""
Test script to verify the AI Sales Bot setup.
This script checks if all dependencies are installed and configuration is correct.
"""

import sys
import os
from pathlib import Path


def test_imports():
    """Test if all required packages can be imported."""
    print("🔍 Testing package imports...")
    
    try:
        import aiogram
        print(f"✅ aiogram {aiogram.__version__}")
    except ImportError as e:
        print(f"❌ aiogram import failed: {e}")
        return False
    
    try:
        import litellm
        print(f"✅ litellm {litellm.__version__}")
    except ImportError as e:
        print(f"❌ litellm import failed: {e}")
        return False
    
    try:
        import aiohttp
        print(f"✅ aiohttp {aiohttp.__version__}")
    except ImportError as e:
        print(f"❌ aiohttp import failed: {e}")
        return False
    
    try:
        import pydantic
        print(f"✅ pydantic {pydantic.__version__}")
    except ImportError as e:
        print(f"❌ pydantic import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    return True


def test_configuration():
    """Test if configuration is properly set up."""
    print("\n🔧 Testing configuration...")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("   Please copy env.example to .env and configure your settings")
        return False
    else:
        print("✅ .env file found")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check required variables
    required_vars = {
        'TELEGRAM_BOT_TOKEN': 'Telegram Bot Token',
        'OPENAI_API_KEY': 'OpenAI API Key'
    }
    
    missing_vars = []
    for var, description in required_vars.items():
        value = os.getenv(var)
        if not value:
            missing_vars.append(f"{var} ({description})")
        else:
            # Mask the value for security
            masked_value = value[:8] + "..." if len(value) > 8 else "***"
            print(f"✅ {var}: {masked_value}")
    
    if missing_vars:
        print(f"❌ Missing required variables: {', '.join(missing_vars)}")
        return False
    
    # Check optional variables
    optional_vars = {
        'OPENAI_MODEL': 'gpt-4o',
        'BACKEND_URL': 'http://localhost:8000'
    }
    
    for var, default in optional_vars.items():
        value = os.getenv(var, default)
        print(f"ℹ️  {var}: {value}")
    
    return True


def test_bot_modules():
    """Test if bot modules can be imported."""
    print("\n🤖 Testing bot modules...")
    
    try:
        from bot.config import Config
        print("✅ bot.config")
    except ImportError as e:
        print(f"❌ bot.config import failed: {e}")
        return False
    
    try:
        from bot.ai_agent import AIAgent
        print("✅ bot.ai_agent")
    except ImportError as e:
        print(f"❌ bot.ai_agent import failed: {e}")
        return False
    
    try:
        from bot.handlers import BotHandlers
        print("✅ bot.handlers")
    except ImportError as e:
        print(f"❌ bot.handlers import failed: {e}")
        return False
    
    try:
        from services.backend_client import BackendClient
        print("✅ services.backend_client")
    except ImportError as e:
        print(f"❌ services.backend_client import failed: {e}")
        return False
    
    try:
        from services.conversation_manager import ConversationManager
        print("✅ services.conversation_manager")
    except ImportError as e:
        print(f"❌ services.conversation_manager import failed: {e}")
        return False
    
    return True


def test_config_loading():
    """Test if configuration can be loaded."""
    print("\n⚙️  Testing configuration loading...")
    
    try:
        from bot.config import Config
        config = Config.from_env()
        config.validate()
        print("✅ Configuration loaded and validated successfully")
        return True
    except Exception as e:
        print(f"❌ Configuration loading failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🧪 AI Sales Bot Setup Test")
    print("=" * 40)
    
    tests = [
        ("Package Imports", test_imports),
        ("Configuration", test_configuration),
        ("Bot Modules", test_bot_modules),
        ("Config Loading", test_config_loading)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your bot setup is ready.")
        print("\nTo start the bot, run:")
        print("   python run_bot.py")
        print("   # or")
        print("   python -m bot.main")
    else:
        print("❌ Some tests failed. Please fix the issues above before running the bot.")
        sys.exit(1)


if __name__ == "__main__":
    main()
