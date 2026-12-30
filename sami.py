
# 1. Define your dictionary of ad slogans
ad_slogans = {
    "energy": "Energy ka king Sting",
    "washing powder": "Washing powder Nirma",
    "daag": "Daag acche hain",
    "boost": "Boost is the secret of my energy",
    "mentos": "Dimag ki batti jala de Mentos",
    "maggi": "Maggi 2 minute noodles",
    "vicco": "Vicco Turmeric ayurvedic cream"
}

def get_ad_slogan(user_input):
    clean_input = user_input.lower().strip()
    
    # Direct match check
    if clean_input in ad_slogans:
        return ad_slogans[clean_input]
    
    # Partial match check (if user types part of a word)
    for keyword, slogan in ad_slogans.items():
        if keyword in clean_input or clean_input in keyword:
            return slogan
            
    return "Sorry, no ad found for this keyword!"


# --- Interactive Program Loop ---
print("==========================================")
print("       SIMPLE INDIAN ADS GENERATOR       ")
print("==========================================")

while True:
    user_word = input("\nEnter keyword (or 'exit' to quit): ")
    
    if user_word.lower().strip() == "exit":
        print("Goodbye!")
        break
        
    output_slogan = get_ad_slogan(user_word)
    
    print("\n------------------------------------------")
    print(f"INPUT  : {user_word}")
    print(f"OUTPUT : {output_slogan}")
    print("------------------------------------------")