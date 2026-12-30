import random

greetings = ["hi", "hello", "hey"]
leave = ["bye", "goodbye", "exit", "quit", "see you later",
         "see you", "see ya", "later", "farewell"]

exact_statement = {
    "how are you": "I'm doing well, thank you!",
    "what is your name": "I'm SimpleBot.",
    "what can you do": "I can answer simple questions.",
    "favorite color": "I like blue."
}

bot_greetings = ["Hello!", "Hi there!", "Hey!"]

no_response = [
    "I don't understand.",
    "I'm not sure.",
    "Can you rephrase that?"
]

while True:

    user_input = input("You: ").lower().strip()

    
    if user_input in leave:
        print("Bot: Goodbye!")
        break

    
    elif user_input in greetings:
        print("Bot:", random.choice(bot_greetings))

    
    elif user_input in exact_statement:
        print("Bot:", exact_statement[user_input])

    
    elif "name" in user_input:
        print("Bot:", exact_statement["what is your name"])

    
    elif "how are you" in user_input:
        print("Bot:", exact_statement["how are you"])

    
    elif any(operator in user_input for operator in ["+", "-", "*", "/"]):
        try:
            result = eval(user_input)
            print("Bot: Answer =", result)
        except:
            print("Bot: Please enter a valid mathematical expression.")

    
    else:
        print("Bot:", random.choice(no_response))