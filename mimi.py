
class SimpleChatbot:
    def __init__(self):
        
        self.responses = {
            "hi": "bye",
            "hello": "goodbye",
            "how are you": "I am fine, thank you!",
            "what is your name": "I am a simple Indian Ads Bot.",
            "bye": "See you later!"
        }

    def get_response(self, user_input):
        clean_input = user_input.lower().strip()

        if clean_input in self.responses:
            return self.responses[clean_input]
        else:
            return "Sorry, I don't understand that word yet!"


bot = SimpleChatbot()
print("Chatbot activated! Type 'exit' to quit.\n")

while True:
    user_say = input("You: ")
    
    if user_say.lower().strip() == "exit":
        print("Bot: Goodbye!")
        break
        
    reply = bot.get_response(user_say)
    print(f"Bot: {reply}\n")