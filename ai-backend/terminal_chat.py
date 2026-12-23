import sys
import os

# Ensure the current directory is in the path so 'app' can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.api.chat import chat

def run_terminal_chat():
    print("="*50)
    print("🤖 Welcome to Floating Flavors Terminal Chatbot")
    print("Type 'exit' or 'quit' to stop.")
    print("="*50)
    
    user_id = "terminal_user_1"
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['exit', 'quit']:
                print("Bot: Goodbye!")
                break
            if not user_input.strip():
                continue
            
            payload = {
                "user_id": user_id,
                "message": user_input
            }
            
            response = chat(payload)
            
            # Handle different response formats
            reply_text = response.get('reply') or response.get('message') or "No text response"
            print(f"Bot: {reply_text}")
            
            # Show additional details if available
            if "menu_items" in response:
                for item in response["menu_items"]:
                    print(f"   - {item.get('name', 'Item')} (₹{item.get('price', 0)})")
            
            if "quick_replies" in response:
                print(f"\n   Quick Replies: [{' | '.join(response['quick_replies'])}]")
                
        except KeyboardInterrupt:
            print("\nBot: Goodbye!")
            break
        except Exception as e:
            print(f"System Error: {e}")

if __name__ == "__main__":
    run_terminal_chat()
