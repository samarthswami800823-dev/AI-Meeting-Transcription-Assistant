
import os
import random
import winsound  # Built-in sound module for Windows

class SmartIndianAdsLLM:

    def __init__(self):
        # Categorized Slogan Dataset
        self.ad_data = {
            "drink": {
                "energy": ["Energy ka king Sting", "Boost is the secret of my energy"],
                "sting": ["Energy ka king Sting", "Sting energy drink"],
                "boost": ["Boost is the secret of my energy", "Boost is the source of energy"]
            },
            "cleaning": {
                "washing powder": ["Washing powder Nirma", "Doodh si safedi Nirma se aaye"],
                "nirma": ["Washing powder Nirma"],
                "daag": ["Daag acche hain", "Daag dhul jayenge"],
                "surf excel": ["Surf Excel hai na"]
            },
            "food": {
                "maggi": ["Maggi 2 minute noodles", "Taste bhi health bhi"],
                "mentos": ["Dimag ki batti jala de Mentos", "Mentos the freshmaker"]
            },
            "cosmetic": {
                "vicco": ["Vicco Turmeric ayurvedic cream", "Vicco Turmeric nahi cosmetic"]
            }
        }
        self.history_file = "slogan_history.txt"

    def play_sound(self):
        """Plays a short notification sound when an output is generated"""
        try:
            winsound.Beep(1000, 150)  # Frequency 1000Hz, Duration 150ms
        except Exception:
            pass  # Ignore if running on non-Windows systems

    def save_to_history(self, user_input, output):
        """Saves generated results to a text file"""
        with open(self.history_file, "a", encoding="utf-8") as file:
            file.write(f"INPUT: {user_input} | OUTPUT: {output}\n")

    def find_slogan(self, query):
        clean_query = query.lower().strip()

        # 1. Direct Keyword Search
        for category, keywords in self.ad_data.items():
            if clean_query in keywords:
                return random.choice(keywords[clean_query]), category

        # 2. Category Search (e.g., typing 'food' or 'drink')
        if clean_query in self.ad_data:
            all_category_slogans = []
            for kw_slogans in self.ad_data[clean_query].values():
                all_category_slogans.extend(kw_slogans)
            return random.choice(all_category_slogans), clean_query

        # 3. Partial Keyword Search
        for category, keywords in self.ad_data.items():
            for kw, slogans in keywords.items():
                if kw in clean_query or clean_query in kw:
                    return random.choice(slogans), category

        return None, None

    def add_custom_slogan(self, word, slogan, category="custom"):
        """Allows user to add new slogans dynamically"""
        clean_word = word.lower().strip()
        if category not in self.ad_data:
            self.ad_data[category] = {}
        
        if clean_word not in self.ad_data[category]:
            self.ad_data[category][clean_word] = []
            
        self.ad_data[category][clean_word].append(slogan)
        print(f"✅ Successfully added new slogan for '{clean_word}'!")


# --- Execution Loop ---
bot = SmartIndianAdsLLM()

print("=" * 55)
print("       ADVANCED INDIAN ADS LLM & GENERATOR       ")
print("=" * 55)
print("💡 Categories available: drink, cleaning, food, cosmetic")
print("💡 Keywords: energy, maggi, daag, boost, nirma, etc.\n")

while True:
    user_input = input("👉 Enter Keyword or Category (type 'exit' to stop): ").strip()

    if user_input.lower() == "exit":
        print("\n[ SYSTEM ]: Exiting Program. Goodbye!")
        break

    if not user_input:
        print("⚠️ Please enter a valid word.")
        continue

    # Get slogan prediction
    slogan, category = bot.find_slogan(user_input)

    if slogan:
        bot.play_sound()
        bot.save_to_history(user_input, slogan)
        
        print("\n╔" + "═" * 53 + "╗")
        print("║              📢 GENERATED ADVERTISEMENT             ║")
        print("╠" + "═" * 53 + "╣")
        print(f"║ INPUT    : {user_input.title().ljust(40)} ║")
        print(f"║ CATEGORY : {category.title().ljust(40)} ║")
        print(f"║ OUTPUT   : {slogan.ljust(40)} ║")
        print("╚" + "═" * 53 + "╝\n")
    else:
        print(f"\n❌ Slogan not found for '{user_input}'.")
        add_new = input("Would you like to teach the model a slogan for this word? (yes/no): ").lower().strip()
        
        if add_new == "yes":
            new_slogan = input(f"Enter slogan for '{user_input}': ").strip()
            bot.add_custom_slogan(user_input, new_slogan)
            print()