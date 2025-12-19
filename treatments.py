import tkinter as tk
from tkinter import ttk, messagebox
import abc  # For abstraction

# Abstract base class for pages (Abstraction and Inheritance)
class BasePage(tk.Frame, abc.ABC):
    def __init__(self, parent, db):
        super().__init__(parent, bg='#ffffff')
        self.__db = db  # Encapsulation: Private attribute for database

    @property
    def db(self):
        """Encapsulated getter for database access."""
        return self.__db

    @abc.abstractmethod
    def refresh_data(self):
        """Abstract method for refreshing data (Polymorphism: subclasses override this)."""
        pass

# TreatmentsPage inherits from BasePage (Inheritance)
class TreatmentsPage(BasePage):
    def __init__(self, parent, db):
        super().__init__(parent, db)

   
        # Header
        header_frame = tk.Frame(self, bg='#2e8b57', height=60)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text='🦷 Serenity Dental Clinic - Treatments Management',
                 font=('Arial', 18, 'bold'), bg='#2e8b57', fg='white').pack(side='left', padx=20)
        tk.Label(header_frame, text='Providing quality oral care services',
                 font=('Arial', 10, 'italic'), bg='#2e8b57', fg='#e0f7fa').pack(side='right', padx=20)

        # Top buttons
        top_frame = tk.Frame(self, bg='#ffffff', relief='solid', bd=1, highlightbackground='#ddd', highlightthickness=1)
        top_frame.pack(fill='x', padx=20, pady=10)
        top_inner = tk.Frame(top_frame, bg='#ffffff', padx=20, pady=15)
        top_inner.pack()

        add_btn = tk.Button(top_inner, text='➕ Add New Treatment', bg='#28a745', fg='white',
                            font=('Arial', 11, 'bold'), relief='raised', bd=2, padx=15, pady=8,
                            command=self.add_treatment)
        add_btn.pack(side='left', padx=10)
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg='#218838'))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg='#28a745'))

        # Treeview
        tree_frame = tk.Frame(self, bg='#ffffff', relief='solid', bd=1, highlightbackground='#ddd', highlightthickness=1)
        tree_frame.pack(expand=True, fill='both', padx=20, pady=10)
        tree_inner = tk.Frame(tree_frame, bg='#ffffff', padx=15, pady=15)
        tree_inner.pack(expand=True, fill='both')

        columns = ('id', 'name', 'description', 'price', 'status')  # Status column
        self.tree = ttk.Treeview(tree_inner, columns=columns, show='headings')
        col_widths = {'id': 80, 'name': 200, 'description': 300, 'price': 120, 'status': 100}

        # Updated headings for appeal without overpowering
        self.tree.heading('id', text='Treatment ID')
        self.tree.heading('name', text='Treatment Name')
        self.tree.heading('description', text='Description')
        self.tree.heading('price', text='Price')
        self.tree.heading('status', text='Status')

        for c in columns:
            self.tree.column(c, width=col_widths[c], anchor='center')

        self.tree.tag_configure('oddrow', background='#f8f9fa', foreground='black')
        self.tree.tag_configure('evenrow', background='#e8f4fd', foreground='black')
        self.tree.tag_configure('hover', background='#d1ecf1')
        self.tree.tag_configure('unavailable', background='#f5f5f5', foreground='#999999')  # Gray for unavailable

        v_scroll = ttk.Scrollbar(tree_inner, orient=tk.VERTICAL, command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_inner, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscroll=v_scroll.set, xscroll=h_scroll.set)

        self.tree.pack(side='top', expand=True, fill='both')
        v_scroll.pack(side='right', fill='y')
        h_scroll.pack(side='bottom', fill='x')

        self.tree.bind("<Motion>", self._on_tree_hover)

        # Bottom buttons
        btns_frame = tk.Frame(self, bg='#ffffff', relief='solid', bd=1, highlightbackground='#ddd', highlightthickness=1)
        btns_frame.pack(fill='x', padx=20, pady=15)
        btns_inner = tk.Frame(btns_frame, bg='#ffffff', padx=20, pady=15)
        btns_inner.pack()
        edit_btn = tk.Button(btns_inner, text='✏️ Edit Selected Treatment', bg='#ffc107', fg='black',
                             font=('Arial', 11, 'bold'), relief='raised', bd=2, padx=15, pady=8,
                             command=self.edit_selected)
        edit_btn.pack(side='left', padx=10)
        edit_btn.bind("<Enter>", lambda e: edit_btn.config(bg='#e0a800'))
        edit_btn.bind("<Leave>", lambda e: edit_btn.config(bg='#ffc107'))
        unavailable_btn = tk.Button(btns_inner, text='🚫 Make Unavailable', bg='#dc3545', fg='white',
                                    font=('Arial', 11, 'bold'), relief='raised', bd=2, padx=15, pady=8,
                                    command=self.make_unavailable)
        unavailable_btn.pack(side='left', padx=10)
        unavailable_btn.bind("<Enter>", lambda e: unavailable_btn.config(bg='#c82333'))
        unavailable_btn.bind("<Leave>", lambda e: unavailable_btn.config(bg='#dc3545'))
        # New button to make available
        available_btn = tk.Button(btns_inner, text='✅ Make Available', bg='#28a745', fg='white',
                                  font=('Arial', 11, 'bold'), relief='raised', bd=2, padx=15, pady=8,
                                  command=self.make_available)
        available_btn.pack(side='left', padx=10)
        available_btn.bind("<Enter>", lambda e: available_btn.config(bg='#218838'))
        available_btn.bind("<Leave>", lambda e: available_btn.config(bg='#28a745'))

     
       

        self.refresh_data()  # Initial load

    # -------------------------------
    # Treeview hover (safe)
    # -------------------------------
    def _on_tree_hover(self, event):
        item = self.tree.identify_row(event.y)
        for i in self.tree.get_children():
            current_tags = self.tree.item(i, 'tags')
            base_tag = 'evenrow' if int(i[-1]) % 2 == 0 else 'oddrow'
            if 'unavailable' in current_tags:
                self.tree.item(i, tags=('unavailable',))
            else:
                self.tree.item(i, tags=(base_tag,))
        if item:
            current_tags = self.tree.item(item, 'tags')
            if 'unavailable' in current_tags:
                self.tree.item(item, tags=('unavailable', 'hover'))
            else:
                self.tree.item(item, tags=('hover',))

    # -------------------------------
    # Abstract method implementation
    # -------------------------------
    def refresh_data(self):
        """Refresh treeview with all treatments, showing status."""
        try:
            for r in self.tree.get_children():
                self.tree.delete(r)
            cur = self.db.cursor
            cur.execute('SELECT * FROM treatments')  # Always show all
            for i, row in enumerate(cur.fetchall()):
                status = 'Available' if row['active'] == 1 else 'Unavailable'
                base_tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                tags = ('unavailable',) if row['active'] == 0 else (base_tag,)
                self.tree.insert('', 'end', values=(row['id'], row['name'], row['description'], f"₱{float(row['price']):.2f}", status), tags=tags)
        except Exception as e:
            messagebox.showerror("Database Error", f"Error loading treatments: {str(e)}")
            print(f"Error in refresh_data: {e}")

    # -------------------------------
    # Add/Edit/Make Unavailable/Make Available
    # -------------------------------
    def add_treatment(self):
        self.__open_edit()

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('Select', 'Select a treatment first')
            return
        item = self.tree.item(sel[0])['values']
        if item[4] == 'Unavailable':
            messagebox.showwarning('Unavailable', 'Cannot edit unavailable treatments')
            return
        self.__open_edit(item)

    def make_unavailable(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('Select', 'Select a treatment first')
            return
        item = self.tree.item(sel[0])['values']
        if item[4] == 'Unavailable':
            messagebox.showinfo('Already Unavailable', 'This treatment is already unavailable')
            return
        if not messagebox.askyesno("Confirm", f"Make treatment '{item[1]}' unavailable?"):
            return
        try:
            cur = self.db.cursor
            cur.execute('UPDATE treatments SET active=0 WHERE id=%s', (item[0],))
            self.db.conn.commit()
            self.refresh_data()
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not update: {str(e)}")
            print(f"Error in make_unavailable: {e}")

    def make_available(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('Select', 'Select a treatment first')
            return
        item = self.tree.item(sel[0])['values']
        if item[4] == 'Available':
            messagebox.showinfo('Already Available', 'This treatment is already available')
            return
        if not messagebox.askyesno("Confirm", f"Make treatment '{item[1]}' available?"):
            return
        try:
            cur = self.db.cursor
            cur.execute('UPDATE treatments SET active=1 WHERE id=%s', (item[0],))
            self.db.conn.commit()
            self.refresh_data()
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not update: {str(e)}")
            print(f"Error in make_available: {e}")

        

    # -------------------------------
    # Private edit/add popup
    # -------------------------------
    def __open_edit(self, item=None):
        win = tk.Toplevel(self)
        win.title('Add / Edit Treatment')
        win.config(bg='#f8f9fa')
        win.geometry("600x550")
        win.resizable(False, False)

        tk.Label(win, text='Treatment Name', font=('Arial', 12)).pack(pady=10)
        name = ttk.Entry(win, width=50, font=('Arial', 11))
        name.pack()

        tk.Label(win, text='Description', font=('Arial', 12)).pack(pady=10)
        desc = tk.Text(win, width=50, height=5, font=('Arial', 11))
        desc.pack()

        tk.Label(win, text='Price (₱)', font=('Arial', 12)).pack(pady=10)
        price = ttk.Entry(win, width=25, font=('Arial', 11))
        price.pack()

        # Available checkbox (only for edit, since add defaults to available)
        if item:
            available_var = tk.BooleanVar(value=(item[4] == 'Available'))
            available_check = tk.Checkbutton(win, text='Available', variable=available_var, font=('Arial', 12))
            available_check.pack(pady=10)
        else:
            available_var = tk.BooleanVar(value=True)  # New treatments are available

        if item:
            name.insert(0, item[1])
            desc.insert('1.0', item[2])
            price.insert(0, str(item[3]).replace('₱',''))

        tk.Button(win, text='Save', bg='#28a745', fg='white', font=('Arial', 12, 'bold'), command=lambda: self.__save_treatment(win, name, desc, price, available_var, item)).pack(pady=15)
        tk.Button(win, text='Cancel', bg='#6c757d', fg='white', font=('Arial', 12), command=win.destroy).pack()

    def __save_treatment(self, win, name, desc, price, available_var, item):
        try:
            n = name.get().strip()
            d = desc.get('1.0','end').strip()
            p = price.get().strip()
            a = 1 if available_var.get() else 0
            if not n or not p:
                messagebox.showwarning('Missing', 'Provide name and price')
                return
            float(p)
            cur = self.db.cursor
            if item:
                cur.execute('UPDATE treatments SET name=%s, description=%s, price=%s, active=%s WHERE id=%s', (n,d,p,a,item[0]))
            else:
                cur.execute('INSERT INTO treatments (name,description,price,active) VALUES (%s,%s,%s,%s)', (n,d,p,a))
            self.db.conn.commit()
            self.refresh_data()
            win.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to save: {str(e)}")
            print(f"Error in __save_treatment: {e}")

