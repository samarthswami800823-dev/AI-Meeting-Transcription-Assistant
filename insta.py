import customtkinter as ctk

ctk.set_appearance_mode("light")

app = ctk.CTk()
app.title("Instagram")
app.geometry("1000x650")

# Left Sidebar
sidebar = ctk.CTkFrame(app, width=220)
sidebar.pack(side="left", fill="y")

title = ctk.CTkLabel(
    sidebar,
    text="Instagram",
    font=("Arial", 28, "bold")
)
title.pack(pady=30)

buttons = [
    "⌂  Home",
    "⌕  Search",
    "◉  Explore",
    "▶  Reels",
    "♡  Notifications",
    "✉  Messages",
    "+  Create",
    "○  Profile"
]

for item in buttons:
    btn = ctk.CTkButton(
        sidebar,
        text=item,
        width=180,
        height=40,
        fg_color="transparent",
        text_color="black",
        anchor="w"
    )
    btn.pack(pady=5)

# Main Feed
feed = ctk.CTkFrame(app)
feed.pack(side="left", fill="both", expand=True, padx=20, pady=20)

heading = ctk.CTkLabel(
    feed,
    text="Home",
    font=("Arial", 25, "bold")
)
heading.pack(anchor="w", pady=10)

# Stories
stories = ctk.CTkFrame(feed)
stories.pack(fill="x", pady=10)

for i in range(5):
    story = ctk.CTkButton(
        stories,
        text=f"●\nUser {i+1}",
        width=90,
        height=80,
        fg_color="transparent",
        text_color="black"
    )
    story.pack(side="left", padx=8)

# Post
post = ctk.CTkFrame(feed, width=500, height=400)
post.pack(pady=20)

user = ctk.CTkLabel(
    post,
    text="●  user_123",
    font=("Arial", 16, "bold")
)
user.pack(anchor="w", padx=15, pady=10)

photo = ctk.CTkLabel(
    post,
    text="📷\n\nInstagram Post\n\n[ Image Area ]",
    font=("Arial", 25),
    width=500,
    height=250
)
photo.pack()

actions = ctk.CTkLabel(
    post,
    text="♡   💬   ✈",
    font=("Arial", 25)
)
actions.pack(anchor="w", padx=15, pady=10)

caption = ctk.CTkLabel(
    post,
    text="user_123  Beautiful day! 🌄",
    font=("Arial", 14)
)
caption.pack(anchor="w", padx=15)

app.mainloop()