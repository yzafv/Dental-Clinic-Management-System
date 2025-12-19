import tkinter as tk
from tkinter import messagebox
import tkinter.ttk as ttk
import hashlib
import os
import abc  # For abstraction
from .db import Database  

# Abstract base class for authentication pages (Abstraction and Inheritance)
class BaseAuthPage(tk.Frame, abc.ABC):
    def __init__(self, parent, controller):
        super().__init__(parent, bg='#f0f0f0')
        self.__controller = controller  # Encapsulation: Private controller
        self.__db = controller.db  # Encapsulation: Private database

    @property
    def controller(self):
        """Encapsulated getter for controller."""
        return self.__controller

    @property
    def db(self):
        """Encapsulated getter for database."""
        return self.__db

    @abc.abstractmethod
    def authenticate_user(self, username, password):
        """Abstract method for user authentication (Polymorphism: subclasses override this)."""
        pass

# LoginPage inherits from BaseAuthPage (Inheritance)
class LoginPage(BaseAuthPage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)  # Call parent constructor

        # -------------------------------
        #       STYLE CONFIGURATION
        # -------------------------------
        style = ttk.Style()
        style.configure(
            'TEntry',
            font=('Arial', 11),
            relief='flat',
            borderwidth=2,
            padding=5,
            insertcolor='#000000'
        )
        style.map(
            'TEntry',
            background=[('active', '#e8f4fd'), ('focus', '#e8f4fd')],
            bordercolor=[('focus', '#1f6feb')]
        )
        style.configure('Card.TFrame', background='#ffffff', relief='raised', borderwidth=1)
        style.configure('Title.TLabel', font=('Arial', 20, 'bold'), foreground='#2e8b57', background='#f0f0f0')
        style.configure('Subtitle.TLabel', font=('Arial', 12, 'italic'), foreground='#e0f7fa', background='#2e8b57')

        # -------------------------------
        #       LEFT PANEL
        # -------------------------------
        left = tk.Frame(self, bg='#2e8b57')
        left.place(relx=0, rely=0, relwidth=0.4, relheight=1)

        tk.Frame(left, bg='#1e6b47', height=5).pack(side='bottom', fill='x')

        tk.Label(
            left,
            text='WELCOME TO\nSERENITY DENTAL CLINIC',
            fg='white',
            bg='#2e8b57',
            font=('Arial', 24, 'bold'),
            wraplength=400,
            justify='center'
        ).place(relx=0.5, rely=0.35, anchor='center')

        tk.Label(
            left,
            text='Your Smile, Our Priority',
            fg='#e0f7fa',
            bg='#2e8b57',
            font=('Arial', 12, 'italic')
        ).place(relx=0.5, rely=0.55, anchor='center')

        # -------------------------------
        #       RIGHT PANEL
        # -------------------------------
        right = tk.Frame(self, bg='#f8f9fa')
        right.place(relx=0.4, rely=0, relwidth=0.6, relheight=1)

        form_container = tk.Frame(
            right,
            bg='#ffffff',
            relief='solid',
            bd=1,
            highlightbackground='#ddd',
            highlightthickness=1
        )
        form_container.place(relx=0.5, rely=0.45, anchor='center')

        form = tk.Frame(form_container, bg='#ffffff', padx=40, pady=40)
        form.pack()

        # -------------------------------
        #       USERNAME
        # -------------------------------
        tk.Label(
            form,
            text='Username',
            bg='#ffffff',
            font=('Arial', 12, 'bold'),
            fg='#333333'
        ).grid(row=0, column=0, sticky='w', pady=(0, 8))

        self.username = ttk.Entry(form, width=35, font=('Arial', 11))
        self.username.grid(row=1, column=0, pady=(0, 15))

        # -------------------------------
        #       PASSWORD
        # -------------------------------
        tk.Label(
            form,
            text='Password',
            bg='#ffffff',
            font=('Arial', 12, 'bold'),
            fg='#333333'
        ).grid(row=2, column=0, sticky='w', pady=(0, 8))

        self.password = ttk.Entry(form, width=35, font=('Arial', 11), show='*')
        self.password.grid(row=3, column=0, pady=(0, 10))
        self.password.insert(0, 'Enter password')
        self.password.bind('<FocusIn>', lambda e: self.__clear_placeholder(e, self.password, 'Enter password'))
        self.password.bind('<FocusOut>', lambda e: self.__add_placeholder(e, self.password, 'Enter password'))

        # -------------------------------
        #       SHOW PASSWORD
        # -------------------------------
        self.show_password_var = tk.BooleanVar()

        tk.Checkbutton(
            form,
            text='Show Password',
            variable=self.show_password_var,
            command=self.__toggle_password_visibility,
            bg='#ffffff',
            fg='#555555',
            font=('Arial', 10),
            activebackground='#ffffff',
            selectcolor='#1f6feb'
        ).grid(row=4, column=0, sticky='w', pady=(0, 15))

        # -------------------------------
        #       SUBTEXT
        # -------------------------------
        tk.Label(
            form,
            text='Enter your username and password to access the system.',
            bg='#ffffff',
            fg='#777777',
            font=('Arial', 9, 'italic'),
            wraplength=300,
            justify='center'
        ).grid(row=5, column=0, pady=(0, 15))

        # -------------------------------
        #       LOGIN BUTTON
        # -------------------------------
        login_btn = tk.Button(
            form,
            text='Login',
            width=30,
            command=self.try_login,
            bg='#1f6feb',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief='flat',
            bd=0,
            activebackground='#0056b3',
            activeforeground='white',
            padx=20,
            pady=10
        )
        login_btn.grid(row=6, column=0, pady=(0, 15))

        login_btn.bind('<Enter>', lambda e: login_btn.config(bg='#0056b3', relief='raised', bd=1))
        login_btn.bind('<Leave>', lambda e: login_btn.config(bg='#1f6feb', relief='flat', bd=0))

        # -------------------------------
        #       STATUS LABEL
        # -------------------------------
        self.status_label = tk.Label(
            form,
            text='',
            bg='#ffffff',
            fg='#d9534f',
            font=('Arial', 11, 'bold'),
            justify='center',
            wraplength=300
        )
        self.status_label.grid(row=7, column=0, pady=(10, 0))

        self.bind('<Return>', lambda e: self.try_login())

        # Clear fields on initialization
        self.clear_fields()

    # -------------------------------
    #       PLACEHOLDER HANDLING
    # -------------------------------
    def __clear_placeholder(self, event, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, 'end')
            if entry == self.password:
                entry.config(show='*' if not self.show_password_var.get() else '')

    def __add_placeholder(self, event, entry, placeholder):
        if not entry.get():
            entry.insert(0, placeholder)
            if entry == self.password:
                entry.config(show='')

    # -------------------------------
    #       TOGGLE PASSWORD VISIBILITY
    # -------------------------------
    def __toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password.config(show='')
        else:
            if self.password.get() != 'Enter password':
                self.password.config(show='*')

    # -------------------------------
    #       CLEAR FIELDS
    # -------------------------------
    def clear_fields(self):
        try:
            self.password.delete(0, 'end')
            self.password.insert(0, 'Enter password')
            self.password.config(show='')

            self.username.delete(0, 'end')
            self.status_label.config(text='')
        except Exception as e:
            print(f"Error clearing fields: {e}")

    # -------------------------------
    #       LOGIN FUNCTION
    # -------------------------------
    def try_login(self):
        self.status_label.config(text='Authenticating...', fg='#5bc0de')
        self.update_idletasks()

        u = self.username.get().strip()
        p = self.password.get().strip()

        if u == '' or p in ('', 'Enter password'):
            self.status_label.config(text='Please enter a valid username and password.', fg='#d9534f')
            return

        try:
            if self.authenticate_user(u, p):
                self.status_label.config(text='Login Successful! Redirecting...', fg='#5cb85c')
                self.after(1000, lambda: self.controller.show_frame("Dashboard"))
            else:
                self.status_label.config(text='Invalid username or password. Please try again.', fg='#d9534f')
        except Exception as e:
            self.status_label.config(text='An error occurred. Please try again later.', fg='#d9534f')
            print(f"Error in try_login: {e}")

    # -------------------------------
    #       AUTHENTICATE USER
    # -------------------------------
    def authenticate_user(self, username, password):
        try:
            ph = hashlib.sha256(password.encode()).hexdigest()
            cur = self.db.cursor
            cur.execute("SELECT * FROM users WHERE username=%s AND password_hash=%s", (username, ph))
            user = cur.fetchone()
            return user is not None
        except Exception as e:
            raise Exception(f"Authentication failed: {e}")

    
    def tkraise(self, aboveThis=None):
        """Override tkraise to clear fields whenever the login page becomes visible."""
        super().tkraise(aboveThis)
        self.clear_fields()



