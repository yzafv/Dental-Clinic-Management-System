import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import abc
from datetime import datetime

# Abstract base class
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

# Invoices Page
class InvoicesPage(BasePage):
    def __init__(self, parent, db):
        super().__init__(parent, db)


        # Header
        header = tk.Frame(self, bg='#2e8b57', height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(header, text='💳 Serenity Dental Clinic - Invoices',
                 font=('Arial', 18, 'bold'), fg='white', bg='#2e8b57').pack(side='left', padx=20)
        tk.Label(header, text='Manage invoices and payments',
                 font=('Arial', 10, 'italic'), fg='#e0f7fa', bg='#2e8b57').pack(side='right', padx=20)

        # Top Buttons
        top = tk.Frame(self, bg='#ffffff', pady=10)
        top.pack(fill='x', padx=20)
        tk.Button(top, text='🔄 Refresh', command=self.refresh_data,
                  bg='#1f6feb', fg='white', font=('Arial', 12, 'bold'), padx=15, pady=6).pack(side='left', padx=10)

        # Treeview
        columns = ('id', 'patient', 'treatment', 'amount', 'status', 'created')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col.capitalize())
        self.tree.column('id', width=80, anchor='center')
        self.tree.column('patient', width=200)
        self.tree.column('treatment', width=180)
        self.tree.column('amount', width=120, anchor='center')
        self.tree.column('status', width=100, anchor='center')
        self.tree.column('created', width=140, anchor='center')
        self.tree.pack(expand=True, fill='both', padx=20, pady=10)

        # Bottom Buttons
        btn_frame = tk.Frame(self, bg='#ffffff', pady=10)
        btn_frame.pack(fill='x', padx=20)
        tk.Button(btn_frame, text='✔ Mark Paid', command=self.mark_paid,
                  bg='#2e8b57', fg='white', font=('Arial', 12, 'bold'), padx=15, pady=6).pack(side='left', padx=10)
        tk.Button(btn_frame, text='🗑 Delete', command=self.delete_inv,
                  bg='#d9534f', fg='white', font=('Arial', 12, 'bold'), padx=15, pady=6).pack(side='left', padx=10)

        self.refresh_data()

    def refresh_data(self):
        try:
            for r in self.tree.get_children():
                self.tree.delete(r)
            cur = self.db.cursor
            cur.execute("""
                SELECT inv.id, inv.amount, inv.status, inv.created_at,
                       p.first_name, p.last_name, t.name AS treatment
                FROM invoices inv
                LEFT JOIN patients p ON inv.patient_id = p.id
                LEFT JOIN treatments t ON inv.treatment_id = t.id
                ORDER BY inv.created_at DESC
            """)
            for i, row in enumerate(cur.fetchall()):
                pname = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip()
                amount = f"₱ {float(row['amount']):,.2f}"
                status = '🟩 Paid' if row['status'] == 'Paid' else '🟥 Unpaid'
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                self.tree.insert('', 'end', values=(row['id'], pname, row['treatment'], amount, status, row['created_at']), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def mark_paid(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an invoice to mark as paid.")
            return
        item = self.tree.item(sel[0])['values']
        inv_id = item[0]
        status = item[4]
        if "Paid" in status:
            messagebox.showinfo("Info", "Invoice is already marked as PAID.")
            return
        if messagebox.askyesno("Confirm", "Mark this invoice as PAID?"):
            try:
                cur = self.db.cursor
                cur.execute("UPDATE invoices SET status='Paid' WHERE id=%s", (inv_id,))
                self.db.commit()
                self.refresh_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def delete_inv(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an invoice to delete.")
            return
        item = self.tree.item(sel[0])['values']
        inv_id = item[0]
        if messagebox.askyesno("Confirm", "Delete this invoice permanently?"):
            try:
                cur = self.db.cursor
                cur.execute("DELETE FROM invoices WHERE id=%s", (inv_id,))
                self.db.commit()
                self.refresh_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def new_invoice(self):
        """Popup to add a new invoice."""
        try:
            win = tk.Toplevel(self)
            win.title("New Invoice")
            win.geometry("400x300")
            tk.Label(win, text="Patient ID:").pack(pady=5)
            patient_id = tk.Entry(win)
            patient_id.pack(pady=5)
            tk.Label(win, text="Treatment ID:").pack(pady=5)
            treatment_id = tk.Entry(win)
            treatment_id.pack(pady=5)
            tk.Label(win, text="Amount:").pack(pady=5)
            amount = tk.Entry(win)
            amount.pack(pady=5)

            def save_inv():
                try:
                    pid = int(patient_id.get())
                    tid = int(treatment_id.get())
                    amt = float(amount.get())
                    cur = self.db.cursor
                    cur.execute("INSERT INTO invoices (patient_id, treatment_id, amount, status) VALUES (%s,%s,%s,'Unpaid')",
                                (pid, tid, amt))
                    self.db.commit()
                    win.destroy()
                    self.refresh_data()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            tk.Button(win, text="Save", command=save_inv, bg="#28a745", fg="white").pack(pady=20)
        except Exception as e:
            messagebox.showerror("Error", str(e))
