import tkinter as tk
from tkinter import ttk, messagebox
import abc
import re

# ================= TOOLTIP CLASS =================
class Tooltip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event):
        if self.tooltip:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip, text=self.text, bg="#ffffe0", relief="solid", borderwidth=1, font=("Arial", 10))
        label.pack()

    def hide_tooltip(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

# ================= BASE PAGE =================
class BasePage(tk.Frame, abc.ABC):
    def __init__(self, parent, db):
        super().__init__(parent, bg='#ffffff')
        self.__db = db

    @property
    def db(self):
        return self.__db

    @abc.abstractmethod
    def refresh_data(self):
        pass


# ================= PATIENTS PAGE =================
class PatientsPage(BasePage):
    def __init__(self, parent, db):
        super().__init__(parent, db)

        # ===== Treeview Styling =====
        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("Treeview",
                             font=("Arial", 12),
                             rowheight=32,
                             background="#f8f9fa",
                             fieldbackground="#f8f9fa",
                             foreground="black")
        self.style.configure("Treeview.Heading",
                             font=("Arial", 14, "bold"),
                             background="#2e8b57",
                             foreground="white")
        self.style.map("Treeview.Heading", background=[('active', '#1e6b47')])

        # ===== Header =====
        header_frame = tk.Frame(self, bg='#2e8b57', height=60)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)

        tk.Label(header_frame,
                 text='🦷 Serenity Dental Clinic - Patient Management',
                 font=('Arial', 18, 'bold'),
                 bg='#2e8b57', fg='white').pack(side='left', padx=20)

        tk.Label(header_frame,
                 text='Caring for your oral health needs',
                 font=('Arial', 10, 'italic'),
                 bg='#2e8b57', fg='#e0f7fa').pack(side='right', padx=20)

        # ===== Title =====
        title_frame = tk.Frame(self, bg='#ffffff', bd=1, relief='solid')
        title_frame.pack(fill='x', padx=20, pady=15)

        tk.Label(title_frame,
                 text='👥 Patient Records',
                 font=('Arial', 18, 'bold'),
                 bg='#ffffff', fg='#2e8b57').pack(anchor='w', padx=20, pady=15)

        # ===== Top Controls =====
        top = tk.Frame(self, bg='#ffffff', bd=1, relief='solid')
        top.pack(fill='x', padx=20, pady=10)

        add_btn = tk.Button(top, text='➕ Add Patient',
                            bg='#28a745', fg='white',
                            font=('Arial', 12, 'bold'),
                            padx=20, pady=10,
                            command=self.add_patient)
        add_btn.pack(side='left', padx=10)

        refresh_btn = tk.Button(top, text='🔄 Refresh',
                                bg='#6c757d', fg='white',
                                font=('Arial', 12, 'bold'),
                                padx=20, pady=10,
                                command=self.refresh_data)
        refresh_btn.pack(side='left', padx=10)

        search_frame = tk.Frame(top, bg='#ffffff')
        search_frame.pack(side='right')

        tk.Label(search_frame, text='Search:',
                 font=('Arial', 12),
                 bg='#ffffff').pack(side='left')

        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var,
                  width=30).pack(side='left', padx=10)

        tk.Button(search_frame, text='🔍 Go',
                  bg='#007bff', fg='white',
                  font=('Arial', 12, 'bold'),
                  padx=20, pady=10,
                  command=self.search_patients).pack(side='left', padx=5)

        tk.Button(search_frame, text='❌ Clear',
                  bg='#6c757d', fg='white',
                  font=('Arial', 12, 'bold'),
                  padx=20, pady=10,
                  command=self.clear_search).pack(side='left', padx=5)

        # ===== Treeview =====
        tree_frame = tk.Frame(self, bg='#ffffff', bd=1, relief='solid')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=10)

        # Add inner frame for scrollbars
        tree_inner = tk.Frame(tree_frame, bg='#ffffff')
        tree_inner.pack(expand=True, fill='both')

        columns = ('id', 'first', 'last', 'age', 'gender', 'contact', 'address')
        self.tree = ttk.Treeview(tree_inner, columns=columns, show='headings', style='Treeview')

        # Set column widths to prevent clipping and allow scrolling
        col_widths = {
            'id': 80, 'first': 150, 'last': 150, 'age': 80,
            'gender': 100, 'contact': 150, 'address': 250
        }

        for col in columns:
            self.tree.heading(col, text=col.upper(), command=lambda c=col: self.sort_column(c))
            self.tree.column(col, width=col_widths[col], anchor='center')

        # Add scrollbars
        v_scroll = ttk.Scrollbar(tree_inner, orient=tk.VERTICAL, command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_inner, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscroll=v_scroll.set, xscroll=h_scroll.set)

        self.tree.pack(side='top', expand=True, fill='both')
        v_scroll.pack(side='right', fill='y')
        h_scroll.pack(side='bottom', fill='x')

        self.refresh_data()

        # ===== Bottom Buttons =====
        btns = tk.Frame(self, bg='#ffffff')
        btns.pack(pady=15)

        tk.Button(btns, text='✏️ Edit Selected',
                  bg='#ffc107', fg='black',
                  font=('Arial', 12, 'bold'),
                  padx=20, pady=10,
                  command=self.edit_selected).pack(side='left', padx=10)

        tk.Button(btns, text='🗑️ Delete Selected',
                  bg='#dc3545', fg='white',
                  font=('Arial', 12, 'bold'),
                  padx=20, pady=10,
                  command=self.delete_selected).pack(side='left', padx=10)

    # ================= DATA =================
    def refresh_data(self):
        self.tree.delete(*self.tree.get_children())
        cur = self.db.cursor
        cur.execute("SELECT * FROM patients ORDER BY id ASC")
        for row in cur.fetchall():
            self.tree.insert("", "end", values=(
                row["id"], row["first_name"], row["last_name"],
                row["age"], row["gender"], row["contact"], row["address"]
            ))

    def search_patients(self):
        q = self.search_var.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        cur = self.db.cursor
        cur.execute("""
            SELECT * FROM patients
            WHERE LOWER(first_name) LIKE %s
               OR LOWER(last_name) LIKE %s
        """, (f"%{q}%", f"%{q}%"))
        for row in cur.fetchall():
            self.tree.insert("", "end", values=(
                row["id"], row["first_name"], row["last_name"],
                row["age"], row["gender"], row["contact"], row["address"]
            ))

    def clear_search(self):
        self.search_var.set("")
        self.refresh_data()

    # ================= SORT =================
    def sort_column(self, col):
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        data.sort(reverse=self.tree.heading(col, "text").endswith("▼"))
        for c in self.tree["columns"]:
            self.tree.heading(c, text=c.upper())
        self.tree.heading(col, text=col.upper() + " ▼")
        for index, (_, k) in enumerate(data):
            self.tree.move(k, "", index)

    # ================= CRUD =================
    def add_patient(self):
        self.__open_edit()

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a patient first.")
            return
        self.__open_edit(self.tree.item(sel[0])["values"])

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        pid = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", "Delete this patient?"):
            cur = self.db.cursor
            cur.execute("DELETE FROM patients WHERE id=%s", (pid,))
            self.db.conn.commit()
            self.refresh_data()

    # ================= ADD / EDIT =================
    def __open_edit(self, item=None):
        win = tk.Toplevel(self)
        win.title("Add / Edit Patient")
        win.config(bg='#f8f9fa')
        win.state('zoomed')
        win.resizable(False, False)

        # Header
        header = tk.Frame(win, bg='#2e8b57', height=60)
        header.pack(fill='x', side='top')
        header.pack_propagate(False)
        tk.Label(header, text='👥 Patient Information',
                 font=('Arial', 18, 'bold'), bg='#2e8b57', fg='white').pack(side='left', padx=20)
        tk.Label(header, text='Enter or update patient details below',
                 font=('Arial', 10, 'italic'), bg='#2e8b57', fg='#e0f7fa').pack(side='right', padx=20)

        # Form Container
        form_container = tk.Frame(win, bg='#ffffff', relief='solid', bd=2,
                                  highlightbackground='#ddd', highlightthickness=2)
        form_container.pack(anchor='center', pady=30, padx=30)

        form = tk.Frame(form_container, bg='#ffffff', padx=40, pady=40)
        form.pack(fill='x')
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=2)

        labels = ["First Name", "Last Name", "Age", "Gender", "Contact", "Address"]
        entries = {}

        for i, label in enumerate(labels):
            lbl = tk.Label(
                form,
                text=f"{'👤' if 'Name' in label else '📅' if label == 'Age' else '⚥' if label == 'Gender' else '📞' if label == 'Contact' else '🏠'} {label} *",
                bg='#ffffff',
                font=('Arial', 12, 'bold'),
                fg='#2e8b57',
                anchor='w'
            )
            lbl.grid(row=i, column=0, sticky='w', pady=(15, 5), padx=(0, 20))

            if label == "Gender":
                e = ttk.Combobox(form, values=["Male", "Female"], state="readonly", width=35,
                                 font=('Arial', 11))
                e.grid(row=i, column=1, sticky='ew', pady=(15, 5))
            elif label == "Address":
                text_frame = tk.Frame(form, bg='#ffffff')
                text_frame.grid(row=i, column=1, sticky='ew', pady=(15, 5))
                e = tk.Text(text_frame, width=35, height=4, font=('Arial', 11), wrap='word',
                            relief='sunken', bd=2, highlightbackground='#ddd', highlightthickness=1)
                e.pack(side='left', fill='both', expand=True)
                text_scroll = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=e.yview)
                text_scroll.pack(side='right', fill='y')
                e.config(yscrollcommand=text_scroll.set)
            else:
                e = tk.Entry(form, width=35, font=('Arial', 11), relief='sunken', bd=2,
                             highlightbackground='#ddd', highlightthickness=1)
                e.grid(row=i, column=1, sticky='ew', pady=(15, 5))

            entries[label] = e

        if item:
            entries["First Name"].insert(0, item[1])
            entries["Last Name"].insert(0, item[2])
            entries["Age"].insert(0, item[3])
            entries["Gender"].set(item[4])
            entries["Contact"].insert(0, item[5])
            entries["Address"].insert("1.0", item[6])

        # Buttons
        btns = tk.Frame(form, bg='#ffffff')
        btns.grid(row=len(labels), column=0, columnspan=2, pady=(40, 0))

        save_btn = tk.Button(btns, text='💾 Save Patient', bg='#28a745', fg='white',
                             font=('Arial', 12, 'bold'), padx=20, pady=10, relief='raised', bd=3,
                             command=lambda: self.__save_patient(win, entries, item))
        save_btn.pack(side='left', padx=15)
        Tooltip(save_btn, "Save the patient information")

        cancel_btn = tk.Button(btns, text='❌ Cancel', bg='#6c757d', fg='white',
                               font=('Arial', 12, 'bold'), padx=20, pady=10, relief='raised', bd=3,
                               command=win.destroy)
        cancel_btn.pack(side='left', padx=15)
        Tooltip(cancel_btn, "Cancel and close without saving")

        # Footer
        footer = tk.Frame(win, bg='#2e8b57', height=40)
        footer.pack(fill='x', side='bottom')
        tk.Label(footer, text='© 2023 Serenity Dental Clinic | Secure and confidential',
                 fg='white', bg='#2e8b57', font=('Arial', 10)).pack(pady=5)

    # ================= SAVE =================
    def __save_patient(self, win, entries, item=None):
        # Gather values
        first = entries["First Name"].get().strip()
        last = entries["Last Name"].get().strip()
        age = entries["Age"].get().strip()
        gender = entries["Gender"].get().strip()
        contact = entries["Contact"].get().strip()
        address = entries["Address"].get("1.0", "end").strip()

        # Validation
        if not first or not last or not age or not gender or not contact or not address:
            messagebox.showerror("Validation Error", "All fields are required.")
            return

        if not age.isdigit():
            messagebox.showerror("Validation Error", "Age must be a number.")
            return

        # Philippine phone number validation
        # Accepts: 09XXXXXXXXX (11 digits) or +639XXXXXXXXX (13 digits)
        ph_pattern = re.compile(r'^(09\d{9}|\+639\d{9})$')
        if not ph_pattern.match(contact):
            messagebox.showerror("Validation Error", "Contact must be a valid Philippine phone number (e.g., 09123456789 or +639123456789).")
            return

        try:
            cur = self.db.cursor

            if item:
                cur.execute("""
                    UPDATE patients
                    SET first_name=%s, last_name=%s, age=%s, gender=%s,
                        contact=%s, address=%s
                    WHERE id=%s
                """, (first, last, age, gender, contact, address, item[0]))
                self.db.conn.commit()
                messagebox.showinfo("Updated", "Patient record updated successfully.")
            else:
                cur.execute("""
                    INSERT INTO patients (first_name, last_name, age, gender, contact, address)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (first, last, age, gender, contact, address))
                self.db.conn.commit()
                messagebox.showinfo("Saved", "New patient added successfully.")

            win.destroy()
            self.refresh_data()

        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save patient:\n{e}")
