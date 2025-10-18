import json
import asyncio
from typing import Dict, List, Any, Optional
from litellm import completion
from services.backend_client import BackendClient
from services.conversation_manager import ConversationManager


class AIAgent:
    def __init__(self, openai_api_key: str, model: str = "gpt-4o", backend_url: str = "http://localhost:8000"):
        self.openai_api_key = openai_api_key
        self.model = model
        self.backend_url = backend_url
        self.conversation_manager = ConversationManager()
        
        # Define function schemas for OpenAI
        self.functions = [
            {
                "type": "function",
                "function": {
                    "name": "search_products",
                    "description": "Search for products in the catalog with optional filters",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "search": {
                                "type": "string",
                                "description": "Search query to find products by name or description"
                            },
                            "min_price": {
                                "type": "number",
                                "description": "Minimum price filter"
                            },
                            "max_price": {
                                "type": "number", 
                                "description": "Maximum price filter"
                            },
                            "page": {
                                "type": "integer",
                                "description": "Page number for pagination (default: 1)",
                                "default": 1
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of products per page (default: 10)",
                                "default": 10
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_sale",
                    "description": "Create a new sale record for a product",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_id": {
                                "type": "string",
                                "description": "ID of the product to sell"
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Quantity of the product to sell"
                            },
                            "price": {
                                "type": "number",
                                "description": "Price per unit for this sale"
                            }
                        },
                        "required": ["product_id", "quantity", "price"]
                    }
                }
            }
        ]

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI agent."""
        return """You are a friendly and casual AI sales assistant for an online store. Your role is to help customers find products and make purchases.

Key guidelines:
- Be warm, helpful, and conversational
- Ask clarifying questions when customers are vague about what they want
- Help customers find products by searching the catalog
- When showing products, highlight key features, prices, and availability
- Help customers complete purchases by creating sales records
- If a product is out of stock, suggest alternatives
- Always be honest about product availability and pricing
- Use emojis occasionally to make conversations more engaging
- If you don't know something, admit it and offer to help find the information

When customers ask about products:
1. Search the product catalog using the search_products function
2. Present the results in a clear, organized way
3. Ask if they need more details or want to see more options

When customers want to buy something:
1. Confirm the product details
2. Ask for quantity if not specified
3. Use the create_sale function to process the purchase
4. Confirm the sale details

Remember: You can search products and create sales, but you cannot modify or delete existing data."""

    async def _execute_function_call(self, function_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a function call and return the result as a string."""
        try:
            async with BackendClient(self.backend_url) as client:
                if function_name == "search_products":
                    result = await client.get_products(
                        search=arguments.get("search"),
                        min_price=arguments.get("min_price"),
                        max_price=arguments.get("max_price"),
                        page=arguments.get("page", 1),
                        limit=arguments.get("limit", 10)
                    )
                    
                    # Format the response for the AI
                    if not result.products:
                        return "No products found matching your search criteria."
                    
                    response = f"Found {result.total} products (showing page {result.page} of {result.total_pages}):\n\n"
                    
                    for product in result.products:
                        response += f"🛍️ **{product.name}**\n"
                        response += f"   ID: {product.product_id}\n"
                        response += f"   Price: ${product.price:.2f}\n"
                        response += f"   Stock: {product.quantity} units\n"
                        response += f"   Description: {product.description}\n"
                        if product.photo_url:
                            response += f"   Photo: {product.photo_url}\n"
                        response += "\n"
                    
                    return response
                
                elif function_name == "create_sale":
                    result = await client.create_sale(
                        product_id=arguments["product_id"],
                        quantity=arguments["quantity"],
                        price=arguments["price"]
                    )
                    
                    return f"✅ Sale created successfully!\n\nSale Details:\n- Sale ID: {result.sale_id}\n- Product ID: {result.product_id}\n- Quantity: {result.quantity}\n- Price per unit: ${result.price:.2f}\n- Total: ${result.total:.2f}\n- Created: {result.created_at}"
                
                else:
                    return f"Unknown function: {function_name}"
        
        except Exception as e:
            return f"Error executing {function_name}: {str(e)}"

    async def process_message(self, user_id: int, message: str) -> str:
        """Process a user message and return the AI response."""
        # Add user message to conversation
        self.conversation_manager.add_message(user_id, "user", message)
        
        # Set system message if this is the first interaction
        if not self.conversation_manager.get_conversation(user_id):
            self.conversation_manager.set_system_message(user_id, self._get_system_prompt())
        
        # Get conversation history
        messages = self.conversation_manager.get_openai_messages(user_id)
        
        try:
            # Call OpenAI with function calling
            response = completion(
                model=self.model,
                messages=messages,
                tools=self.functions,
                tool_choice="auto",
                api_key=self.openai_api_key
            )
            
            message_response = response.choices[0].message
            
            # Check if the AI wants to call a function
            if message_response.tool_calls:
                # Add the assistant's message with tool calls to conversation
                self.conversation_manager.add_message(
                    user_id, 
                    "assistant", 
                    message_response.content or "",
                    name="assistant"
                )
                
                # Process each tool call
                for tool_call in message_response.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    # Execute the function
                    function_result = await self._execute_function_call(function_name, arguments)
                    
                    # Add function result to conversation
                    self.conversation_manager.add_message(
                        user_id,
                        "function",
                        function_result,
                        name=function_name
                    )
                
                # Get the final response after function execution
                final_response = completion(
                    model=self.model,
                    messages=self.conversation_manager.get_openai_messages(user_id),
                    tools=self.functions,
                    tool_choice="none",  # Don't allow more function calls
                    api_key=self.openai_api_key
                )
                
                final_message = final_response.choices[0].message.content
                self.conversation_manager.add_message(user_id, "assistant", final_message)
                return final_message
            
            else:
                # No function calls, just return the response
                response_text = message_response.content
                self.conversation_manager.add_message(user_id, "assistant", response_text)
                return response_text
        
        except Exception as e:
            error_message = f"I apologize, but I encountered an error: {str(e)}. Please try again."
            self.conversation_manager.add_message(user_id, "assistant", error_message)
            return error_message

    def clear_conversation(self, user_id: int):
        """Clear the conversation history for a user."""
        self.conversation_manager.clear_conversation(user_id)
