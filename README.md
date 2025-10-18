# AI Sales Telegram Bot

An intelligent Telegram bot that acts as a sales assistant, helping customers find products and make purchases through natural conversation. The bot uses OpenAI's GPT-4 for natural language processing and function calling to interact with a backend API.

## Features

- 🤖 **AI-Powered Conversations**: Uses OpenAI GPT-4 for natural language understanding
- 🔍 **Product Search**: Search products by name, description, or price range
- 💰 **Price Filtering**: Filter products by minimum and maximum price
- 🛒 **Sales Processing**: Create sales records directly through the bot
- 💬 **Multi-User Support**: Handle multiple customers simultaneously
- 📝 **Conversation History**: Maintains context for each user
- 🔧 **Function Calling**: AI can call backend APIs to search products and create sales

## Project Structure

```
ai-seller/
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
├── README.md                # This file
├── bot/
│   ├── __init__.py
│   ├── main.py              # Bot entry point
│   ├── config.py            # Configuration management
│   ├── handlers.py          # Telegram message handlers
│   └── ai_agent.py          # AI agent with function calling
└── services/
    ├── __init__.py
    ├── backend_client.py    # Backend API client
    └── conversation_manager.py  # Chat history management
```

## Prerequisites

- Python 3.8 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- OpenAI API Key
- Backend API running (with products and sales endpoints)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ai-seller
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   .venv/Scripts/activate  # On Windows
   # or
   source .venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` file with your credentials:
   ```env
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4o
   BACKEND_URL=http://localhost:8000
   ```

## Backend API Requirements

The bot expects a backend API with the following endpoints:

### GET /products
Search and retrieve products with pagination and filters.

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `limit` (int): Items per page (default: 10)
- `search` (string, optional): Search query
- `min_price` (float, optional): Minimum price filter
- `max_price` (float, optional): Maximum price filter

**Response:**
```json
{
  "products": [
    {
      "product_id": "string",
      "photo_url": "string",
      "name": "string",
      "description": "string",
      "price": 0.0,
      "quantity": 0
    }
  ],
  "total": 0,
  "page": 0,
  "limit": 0,
  "total_pages": 0
}
```

### POST /sales
Create a new sale record.

**Request Body:**
```json
{
  "product_id": "string",
  "quantity": 0,
  "price": 0.0
}
```

**Response:**
```json
{
  "sale_id": "string",
  "product_id": "string",
  "quantity": 0,
  "price": 0.0,
  "total": 0.0,
  "created_at": "string"
}
```

## Running the Bot

1. **Make sure your backend API is running** on the configured URL (default: http://localhost:8000)

2. **Start the bot:**
   ```bash
   python -m bot.main
   ```

3. **Test the bot** by sending `/start` to your bot on Telegram

## Usage

### Bot Commands

- `/start` - Welcome message and introduction
- `/help` - Show available commands and usage
- `/clear` - Clear conversation history and start fresh

### Example Interactions

**Searching for products:**
```
User: I'm looking for laptops under $1000
Bot: I'll search for laptops under $1000 for you...
[Bot searches backend API and shows results]
```

**Getting product details:**
```
User: Show me all products with 'phone' in the name
Bot: Let me search for products with 'phone' in the name...
[Bot shows formatted product list]
```

**Making a purchase:**
```
User: I want to buy product ID abc123, quantity 2
Bot: I'll help you create that sale...
[Bot creates sale record and confirms details]
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Telegram bot token from BotFather | Required |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `OPENAI_MODEL` | OpenAI model to use | `gpt-4o` |
| `BACKEND_URL` | Backend API base URL | `http://localhost:8000` |

### AI Agent Configuration

The AI agent uses a friendly and casual personality. You can modify the system prompt in `bot/ai_agent.py` to change the bot's behavior.

## Development

### Adding New Functions

To add new AI functions:

1. **Define the function schema** in `bot/ai_agent.py`:
   ```python
   {
       "type": "function",
       "function": {
           "name": "your_function_name",
           "description": "Function description",
           "parameters": {
               "type": "object",
               "properties": {
                   "param1": {"type": "string", "description": "Parameter description"}
               }
           }
       }
   }
   ```

2. **Implement the function** in `_execute_function_call` method

3. **Add backend client method** if needed

### Error Handling

The bot includes comprehensive error handling:
- Backend API failures are reported to users politely
- OpenAI API errors include retry logic
- Invalid function calls are validated before execution
- Network errors are caught and reported

## Troubleshooting

### Common Issues

1. **Bot not responding:**
   - Check if environment variables are set correctly
   - Verify backend API is running and accessible
   - Check logs for error messages

2. **OpenAI API errors:**
   - Verify API key is correct and has sufficient credits
   - Check if the model name is correct

3. **Backend connection issues:**
   - Ensure backend URL is correct
   - Check if backend API is running
   - Verify CORS settings if running on different ports

### Logs

The bot logs important events and errors. Check the console output for debugging information.

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
