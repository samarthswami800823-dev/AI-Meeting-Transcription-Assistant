import collections as c

class IndianAdsLLM:

    def __init__(self):
        self.bigram_count = c.defaultdict(c.Counter)

    def train(self, dataset):
        for sentence in dataset:
            tokens = sentence.lower().split()
            for i in range(len(tokens) - 1):
                current_word = tokens[i]
                next_word = tokens[i + 1]
                self.bigram_count[current_word][next_word] += 1

    def predict_next_word(self, word):
        word = word.lower()
        if word not in self.bigram_count:
            return None
        next_words = self.bigram_count[word]
        return next_words.most_common(1)[0][0]
    def generate_ad(self, start_word, max_words=3):
        current_word = start_word.lower()
        if current_word not in self.bigram_count:
            return "Sorry, this word is not in my training data."
        result = [current_word]
        for _ in range(max_words - 1):
            next_words = self.bigram_count[current_word]
            if not next_words:
                break
            next_word = next_words.most_common(1)[0][0]
            result.append(next_word)
            current_word = next_word
        return " ".join(result)
ads = [
    "Boost is the secret of my energy",
    "Boost is the source of energy",

    "Washing powder Nirma washing powder Nirma",

    "Daag acche hain",
    "Surf Excel hai na",

    "Dimag ki batti jala de Mentos",
    "Mentos the freshmaker",

    "Energy ka king Sting",
    "Sting energy drink",
    "Vicco Turmeric nahi cosmetic",
    "Vicco Turmeric ayurvedic cream",

    "Taste bhi health bhi",
    "Maggi 2 minute noodles",

    "Zindagi ke saath bhi zindagi ke baad bhi",

    "Daag dhul jayenge",
    "Power of freshness",

    "India ka apna smartphone",
    "Smart choice smart life"
    ""
]
model = IndianAdsLLM()
print("Training Indian Ads LLM...")
model.train(ads)
start_word = input("Enter starting word: ")
generated_ad = model.generate_ad(start_word, 10)
print()
print("Generated Advertisement:")
print(generated_ad)