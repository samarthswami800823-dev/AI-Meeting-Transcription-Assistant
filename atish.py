import customtkinter as tk

class Demo(tk.CTk):
  def __init__(self):
    super().__init__()
    self.title("Demo")
    self.geometry("400x300")
    self.resizable(False,False)


    self.btn = tk.CTkButton(self,text="open",width=100,height=50,corner_radius=10,fg_color="white",hover_color="red",text_color="blue", command=self.Top_level)
    self.btn.place(relx = 0.5,rely=0.5,anchor="center")

  def Top_level(self):
     self.top = tk.CTkToplevel(self)
     self.Entry = tk.CTkEntry(self.top,placeholder_text="Enter your name")
     self.Entry.pack(padx=5,pady=5)


            
if __name__ == "__main__":
    app = Demo()
    app.mainloop()
