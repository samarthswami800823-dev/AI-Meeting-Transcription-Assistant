import difflib
import tkinter as tk
import customtkinter as ctk


# =========================================================================
# 1. MiniLLM Engine (Learning + Word-by-Word Streaming)
# =========================================================================
class MiniLLM:

    def __init__(self):
        self.bigram_count = {}
        self.vocab = set()

        self.slang_map = {
            "u": "you",
            "ur": "your",
            "r": "are",
            "bcoz": "because",
            "pls": "please",
            "plz": "please",
            "thx": "thanks",
            "ty": "thank",
        }

    def learn_sentence(self, sentence):
        tokens = self.normalize_text(sentence).split()
        if not tokens:
            return

        for t in tokens:
            self.vocab.add(t)

        for i in range(len(tokens) - 1):
            curr_w = tokens[i]
            next_w = tokens[i + 1]

            if curr_w not in self.bigram_count:
                self.bigram_count[curr_w] = {}

            if next_w not in self.bigram_count[curr_w]:
                self.bigram_count[curr_w][next_w] = 0

            self.bigram_count[curr_w][next_w] += 1

    def train(self, dataset):
        for paragraph in dataset:
            for sentence in paragraph.split("."):
                self.learn_sentence(sentence)

    def normalize_text(self, text):
        clean = (
            text.lower()
            .replace(",", "")
            .replace("!", "")
            .replace("?", "")
            .replace(";", "")
        )
        words = clean.split()
        normalized = [self.slang_map.get(w, w) for w in words]
        return " ".join(normalized)

    def correct_word(self, word):
        word = self.slang_map.get(word.lower(), word.lower())
        if word in self.bigram_count or word in self.vocab:
            return word

        matches = difflib.get_close_matches(
            word, list(self.vocab), n=1, cutoff=0.75
        )
        return matches[0] if matches else word

    def predict_next(self, word):
        word = self.correct_word(word)
        if word not in self.bigram_count:
            return None

        counts = self.bigram_count[word]
        total = sum(counts.values())
        probs = {k: v / total for k, v in counts.items()}
        return max(probs, key=probs.get)

    def generate_paragraph_continuation(self, text, max_words=15):
        if not text:
            return ""

        # Case 1: Trailing space -> Suggest next words
        if text.endswith(" "):
            tokens = text.strip().lower().split()
            if not tokens:
                return ""
            last_w = self.correct_word(tokens[-1])

            chain = []
            curr = last_w
            visited = set()

            for _ in range(max_words):
                nxt = self.predict_next(curr)
                if not nxt or (curr, nxt) in visited:
                    break
                visited.add((curr, nxt))
                chain.append(nxt)
                curr = nxt

            return (" " + " ".join(chain)) if chain else ""

        # Case 2: In middle of typing a word -> complete prefix + chain
        tokens = text.lower().split()
        prefix = tokens[-1]
        norm_prefix = self.slang_map.get(prefix, prefix)

        candidates = [
            w for w in sorted(self.vocab) if w.startswith(norm_prefix)
        ]
        if candidates:
            matched_word = candidates[0]
            remainder = matched_word[len(prefix) :]

            chain = []
            curr = matched_word
            visited = set()

            for _ in range(max_words - 1):
                nxt = self.predict_next(curr)
                if not nxt or (curr, nxt) in visited:
                    break
                visited.add((curr, nxt))
                chain.append(nxt)
                curr = nxt

            follow_up = (" " + " ".join(chain)) if chain else ""
            return remainder + follow_up

        return ""


# Initial training corpus
starter_corpus = [
    "Artificial intelligence is transforming the way we work communicate and build modern software.",
    "Machine learning models learn patterns directly from large datasets to predict future outcomes.",
    "Washing powder Nirma gives clean and bright clothes every single time.",
    "Boost is the secret of my energy and strength throughout the day.",
    "Dimag ki batti jala de Mentos for fresh thinking.",
    "How are you doing today I hope you are having a wonderful and productive day.",
    "Eat five star do nothing and enjoy your free time peacefully.",
]

model = MiniLLM()
model.train(starter_corpus)


# =========================================================================
# 2. Text-Only UI (Tab-Only Word-by-Word Suggestion)
# =========================================================================
class WordByWordWriter(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("MiniLLM Text Completer")
        self.geometry("900x600")
        self.minsize(600, 400)

        ctk.set_appearance_mode("dark")
        self.configure(fg_color="#181825")

        self.ghost_text = ""

        # Minimal Hint
        self.hint = ctk.CTkLabel(
            self,
            text="[ Tab ] : Accept 1 Word at a time   •   [ Shift + Tab ] : Accept Full Sentence   •   [ Enter ] : Learn & Newline",
            font=ctk.CTkFont(size=12),
            text_color="#89b4fa",
        )
        self.hint.pack(side="top", anchor="w", padx=30, pady=(15, 5))

        # Main Text Editor
        self.editor = tk.Text(
            self,
            bg="#1e1e2e",
            fg="#cdd6f4",
            insertbackground="#89b4fa",
            font=("Segoe UI", 15),
            relief="flat",
            bd=0,
            padx=25,
            pady=20,
            wrap="word",
            undo=True,
        )
        self.editor.pack(fill="both", expand=True, padx=30, pady=(0, 25))

        # Colors
        self.editor.tag_configure("user_text", foreground="#cdd6f4")
        self.editor.tag_configure("ghost", foreground="#6c7086")

        # Key Bindings
        self.editor.bind("<KeyRelease>", self.on_key_release)
        self.editor.bind("<Tab>", self.accept_single_word)
        self.editor.bind("<Shift-Tab>", self.accept_all_ghost)
        self.editor.bind("<Return>", self.on_enter_pressed)

        # Linux-specific event catch to prevent Windows / macOS TclErrors
        try:
            self.editor.bind("<ISO_Left_Tab>", self.accept_all_ghost)
        except tk.TclError:
            pass

        self.editor.focus_set()

    def get_real_content(self):
        content = self.editor.get("1.0", "end-1c")
        if self.ghost_text and content.endswith(self.ghost_text):
            return content[: -len(self.ghost_text)]
        return content

    def remove_ghost(self):
        if self.ghost_text:
            self.editor.tag_remove("ghost", "1.0", "end")
            content = self.editor.get("1.0", "end-1c")
            if content.endswith(self.ghost_text):
                start_idx = f"end - 1c - {len(self.ghost_text)} chars"
                self.editor.delete(start_idx, "end - 1c")
            self.ghost_text = ""

    def on_key_release(self, event):
        ignore_keys = [
            "Tab",
            "Return",
            "Shift_L",
            "Shift_R",
            "Control_L",
            "Control_R",
            "Alt_L",
            "Alt_R",
            "Up",
            "Down",
            "Left",
            "Right",
            "Escape",
            "Caps_Lock",
        ]
        if event.keysym in ignore_keys:
            return

        self.remove_ghost()

        raw_text = self.get_real_content()
        if not raw_text.strip():
            self.ghost_text = ""
            return

        # Continuous Learning
        model.learn_sentence(raw_text)

        # Generate continuation
        suggestion = model.generate_paragraph_continuation(
            raw_text, max_words=15
        )

        if suggestion:
            self.ghost_text = suggestion
            cursor_pos = self.editor.index("insert")
            self.editor.insert("end", suggestion, "ghost")
            self.editor.mark_set("insert", cursor_pos)

    def accept_single_word(self, event=None):
        """Pressing Tab accepts ONLY the next word."""
        if not self.ghost_text:
            return "break"

        gt = self.ghost_text

        # Detect leading space
        leading_spaces = len(gt) - len(gt.lstrip(" "))
        after_spaces = gt[leading_spaces:]

        if not after_spaces:
            accepted_chunk = gt
            remaining_ghost = ""
        else:
            # Extract just the first word
            parts = after_spaces.split(" ", 1)
            first_word = parts[0]
            accepted_chunk = gt[:leading_spaces] + first_word
            remaining_ghost = (" " + parts[1]) if len(parts) > 1 else ""

        # Remove ghost text
        self.remove_ghost()

        # Insert accepted word as real user text
        self.editor.insert("insert", accepted_chunk, "user_text")

        # Keep remaining prediction as ghost text
        if remaining_ghost:
            self.ghost_text = remaining_ghost
            cursor_pos = self.editor.index("insert")
            self.editor.insert("end", remaining_ghost, "ghost")
            self.editor.mark_set("insert", cursor_pos)
        else:
            self.ghost_text = ""
            self.on_key_release(event)

        return "break"

    def accept_all_ghost(self, event=None):
        """Shift+Tab accepts the entire suggestion chain at once."""
        if self.ghost_text:
            accepted = self.ghost_text
            self.remove_ghost()
            self.editor.insert("insert", accepted, "user_text")
            self.ghost_text = ""
            self.on_key_release(event)
        return "break"

    def on_enter_pressed(self, event):
        self.remove_ghost()
        content = self.get_real_content()
        model.learn_sentence(content)
        return None


if __name__ == "__main__":
    app = WordByWordWriter()
    app.mainloop()