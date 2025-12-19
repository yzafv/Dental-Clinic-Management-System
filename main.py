import tkinter as tk
from modules.login import LoginPage
from modules.dashboard import Dashboard
from modules.db import Database

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dental Clinic Management System")
        self.geometry("1000x600")
        self.resizable(False, False)

        # Initialize DB connection (will create DB/tables if missing)
        self.db = Database()

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (LoginPage, Dashboard):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginPage")

    def show_frame(self, name):
        frame = self.frames[name]
        frame.tkraise()


if __name__ == '__main__':
    app = App()
    app.mainloop()

