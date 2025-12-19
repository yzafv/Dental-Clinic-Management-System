import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
from datetime import datetime
from dateutil.relativedelta import relativedelta
import abc

# ================= CONFIG =================
MAX_MONTHS_AHEAD = 3
CLINIC_OPEN_HOUR = 8
CLINIC_CLOSE_HOUR = 17


# ================= BASE PAGE =================
class BasePage(tk.Frame, abc.ABC):
    def __init__(self, parent, db):
        super().__init__(parent, bg='#f4f6f9')
        self.__db = db

    @property
    def db(self):
        return self.__db

    @abc.abstractmethod
    def refresh_data(self):
        pass


# ================= APPOINTMENTS PAGE =================
class AppointmentsPage(BasePage):
    def __init__(self, parent, db):
        super().__init__(parent, db)

        # ================= HEADER =================
        header = tk.Frame(self, bg="#2e8b57", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="📅 Serenity Dental Clinic - Appointments",
            font=("Arial", 22, "bold"), fg="white", bg="#2e8b57"
        ).pack(pady=10)

        tk.Label(
            header, text="Manage appointments efficiently",
            font=("Arial", 12, "italic"), fg="#e0f7fa", bg="#2e8b57"
        ).pack()

        # ================= TOP BUTTONS =================
        top = tk.Frame(self, bg="#f4f6f9", pady=10)
        top.pack(fill="x")

        tk.Button(
            top, text="➕ New Appointment",
            command=self.new_appointment,
            bg="#1f6feb", fg="white",
            font=("Arial", 12, "bold"), padx=10, pady=4
        ).pack(side="left", padx=10)

        tk.Button(
            top, text="🔄 Refresh",
            command=self.refresh_data,
            bg="#6c757d", fg="white",
            font=("Arial", 12, "bold"), padx=10, pady=4
        ).pack(side="left", padx=10)

        # ================= TREEVIEW =================
        frame = tk.Frame(self, bg="#f4f6f9")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("id", "patient", "treatment", "datetime", "status")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col.capitalize())

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("patient", width=250)
        self.tree.column("treatment", width=250)
        self.tree.column("datetime", width=200, anchor="center")
        self.tree.column("status", width=140, anchor="center")

        self.tree.tag_configure("cancelled", background="#ffcccc")
        self.tree.tag_configure("completed", background="#ccffcc")

        self.tree.pack(fill="both", expand=True)

        # ================= BOTTOM BUTTONS =================
        btns = tk.Frame(self, bg="#f4f6f9", pady=10)
        btns.pack(fill="x")

        tk.Button(
            btns, text="✔ Mark Completed",
            command=self.mark_completed,
            bg="#2e8b57", fg="white",
            font=("Arial", 12, "bold"), padx=10
        ).pack(side="left", padx=10)

        tk.Button(
            btns, text="✖ Cancel",
            command=self.cancel_appt,
            bg="#ff9800", fg="white",
            font=("Arial", 12, "bold"), padx=10
        ).pack(side="left", padx=10)

        tk.Button(
            btns, text="🗑 Delete",
            command=self.delete_selected,
            bg="#d9534f", fg="white",
            font=("Arial", 12, "bold"), padx=10
        ).pack(side="left", padx=10)

        self.refresh_data()

    # ================= REFRESH DATA =================
    def refresh_data(self):
        self.tree.delete(*self.tree.get_children())
        cur = self.db.cursor
        cur.execute("""
            SELECT a.id,
                   CONCAT(p.first_name,' ',p.last_name) AS patient,
                   t.name AS treatment,
                   a.appt_datetime,
                   a.status
            FROM appointments a
            LEFT JOIN patients p ON a.patient_id=p.id
            LEFT JOIN treatments t ON a.treatment_id=t.id
            ORDER BY a.appt_datetime DESC
        """)

        for r in cur.fetchall():
            tag = "completed" if r["status"] == "Completed" else "cancelled" if r["status"] == "Cancelled" else ""
            self.tree.insert("", "end", values=(
                r["id"],
                r["patient"],
                r["treatment"],
                r["appt_datetime"].strftime("%Y-%m-%d %I:%M %p"),
                r["status"]
            ), tags=(tag,))

    # ================= NEW APPOINTMENT (ENHANCED UI) =================
    def new_appointment(self):
        win = tk.Toplevel(self)
        win.title("New Appointment")
        win.state('zoomed')
        win.config(bg="#f8f9fa")

        # Header
        popup_header = tk.Frame(win, bg='#2e8b57', height=60)
        popup_header.pack(fill='x', side='top')
        popup_header.pack_propagate(False)
        tk.Label(popup_header, text='📅 Schedule New Appointment',
                 font=('Arial', 18, 'bold'), bg='#2e8b57', fg='white').pack(side='left', padx=20)
        tk.Label(popup_header, text='Select patient, treatment, and date/time',
                 font=('Arial', 10, 'italic'), bg='#2e8b57', fg='#e0f7fa').pack(side='right', padx=20)

        cur = self.db.cursor
        cur.execute("SELECT id, CONCAT(first_name,' ',last_name,' (',gender,')') AS name FROM patients")
        patients = {str(r["id"]): r["name"] for r in cur.fetchall()}

        cur.execute("SELECT id, name FROM treatments WHERE active=1")
        treatments = {str(r["id"]): r["name"] for r in cur.fetchall()}

        # Form Container
        form_container = tk.Frame(win, bg='#ffffff', relief='solid', bd=2,
                                  highlightbackground='#ddd', highlightthickness=2)
        form_container.pack(expand=True, fill='both', padx=50, pady=30)

        form = tk.Frame(form_container, bg='#ffffff', padx=50, pady=50)
        form.pack(expand=True, fill='both')
        form.grid_rowconfigure(0, weight=1)
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=2)

        # Patient Selection
        tk.Label(form, text="👤 Patient", bg='#ffffff', font=('Arial', 14, 'bold'),
                 fg='#2e8b57').grid(row=0, column=0, sticky='w', pady=(10, 5), padx=(0, 20))
        patient_combo = ttk.Combobox(form, values=list(patients.values()), state="normal", width=40,
                                     font=('Arial', 12))
        patient_combo.grid(row=0, column=1, sticky='ew', pady=(10, 5))

        patient_list = list(patients.values())

        def patient_search(event):
            value = patient_combo.get().lower()
            patient_combo["values"] = (
                patient_list if value == ""
                else [p for p in patient_list if value in p.lower()]
            )
            patient_combo.event_generate('<Down>')

        patient_combo.bind("<KeyRelease>", patient_search)

        # Treatment Selection
        tk.Label(form, text="🦷 Treatment", bg='#ffffff', font=('Arial', 14, 'bold'),
                 fg='#2e8b57').grid(row=1, column=0, sticky='w', pady=(10, 5), padx=(0, 20))
        treatment_combo = ttk.Combobox(form, values=list(treatments.values()), state="normal", width=40,
                                       font=('Arial', 12))
        treatment_combo.grid(row=1, column=1, sticky='ew', pady=(10, 5))

        treatment_list = list(treatments.values())

        def treatment_search(event):
            value = treatment_combo.get().lower()
            treatment_combo["values"] = (
                treatment_list if value == ""
                else [t for t in treatment_list if value in t.lower()]
            )
            treatment_combo.event_generate('<Down>')

        treatment_combo.bind("<KeyRelease>", treatment_search)

        # Date Selection
        tk.Label(form, text="📅 Date", bg='#ffffff', font=('Arial', 14, 'bold'),
                 fg='#2e8b57').grid(row=2, column=0, sticky='w', pady=(10, 5), padx=(0, 20))
        now = datetime.now()
        max_date = now + relativedelta(months=MAX_MONTHS_AHEAD)
        cal = Calendar(form, selectmode="day", date_pattern="yyyy-mm-dd", mindate=now.date(), maxdate=max_date.date(), font=('Arial', 12))
        cal.grid(row=2, column=1, sticky='ew', pady=(10, 5))

        # Time Selection
        tk.Label(form, text="⏰ Time", bg='#ffffff', font=('Arial', 14, 'bold'),
                 fg='#2e8b57').grid(row=3, column=0, sticky='w', pady=(10, 5), padx=(0, 20))
        t_frame = tk.Frame(form, bg="#ffffff")
        t_frame.grid(row=3, column=1, sticky='w', pady=(10, 5))

        hour = ttk.Combobox(t_frame, width=8, values=[f"{i:02d}" for i in range(1, 13)], font=('Arial', 12))
        hour.pack(side="left", padx=5)
        tk.Label(t_frame, text=":", bg="#ffffff", font=('Arial', 12)).pack(side="left")

        minute = ttk.Combobox(t_frame, width=8, values=[f"{i:02d}" for i in range(0, 60, 5)], font=('Arial', 12))
        minute.pack(side="left", padx=5)

        ampm = ttk.Combobox(t_frame, width=8, values=["AM", "PM"], font=('Arial', 12))
        ampm.pack(side="left", padx=5)

        # Buttons
        btns = tk.Frame(form, bg='#ffffff')
        btns.grid(row=4, column=0, columnspan=2, pady=(30, 0))

        save_btn = tk.Button(
            btns, text="💾 Save Appointment", bg="#28a745", fg="white",
            font=("Arial", 12, "bold"), padx=15, pady=8, relief='raised', bd=3,
            command=lambda: self.__save_appointment(win, patient_combo, treatment_combo, cal, hour, minute, ampm, patients, treatments)
        )
        save_btn.pack(side='left', padx=20)
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#218838"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg="#28a745"))

        cancel_btn = tk.Button(
            btns, text="❌ Cancel", command=win.destroy,
            bg="#6c757d", fg="white", font=("Arial", 12, "bold"), padx=15, pady=8, relief='raised', bd=3
        )
        cancel_btn.pack(side='left', padx=20)
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg="#5a6268"))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg="#6c757d"))

    # ================= PRIVATE SAVE FUNCTION =================
    def __save_appointment(self, win, patient_combo, treatment_combo, cal, hour, minute, ampm, patients, treatments):
        try:
            patient_id = next((k for k, v in patients.items() if v == patient_combo.get()), None)
            treatment_id = next((k for k, v in treatments.items() if v == treatment_combo.get()), None)
            if not patient_id or not treatment_id:
                messagebox.showwarning("Invalid", "Please select patient and treatment.")
                return

            # Parse date and time
            selected_date = cal.get_date()
            h = int(hour.get())
            m = int(minute.get())
            if ampm.get() == "PM" and h != 12:
                h += 12
            if ampm.get() == "AM" and h == 12:
                h = 0
            appt_dt = datetime.strptime(f"{selected_date} {h:02d}:{m:02d}", "%Y-%m-%d %H:%M")

            now = datetime.now()

            # Validation: Past dates
            if appt_dt <= now:
                messagebox.showerror("Invalid", "Cannot schedule appointments in the past.")
                return

            # Validation: Weekends
            if appt_dt.weekday() >= 5:  # 5=Saturday, 6=Sunday
                messagebox.showerror("Invalid", "Appointments are not allowed on weekends.")
                return

            # Validation: Clinic hours (8 AM - 5 PM)
            if not (CLINIC_OPEN_HOUR <= appt_dt.hour < CLINIC_CLOSE_HOUR):
                messagebox.showerror("Invalid", f"Clinic hours are {CLINIC_OPEN_HOUR} AM to {CLINIC_CLOSE_HOUR-12} PM only.")
                return

            # Validation: Max months ahead
            max_future = now + relativedelta(months=MAX_MONTHS_AHEAD)
            if appt_dt > max_future:
                messagebox.showerror("Invalid", f"Appointments can only be scheduled within {MAX_MONTHS_AHEAD} months.")
                return

            # Validation: Double booking
            cur = self.db.cursor
            cur.execute("SELECT id FROM appointments WHERE appt_datetime = %s AND status != 'Cancelled'", (appt_dt,))
            if cur.fetchone():
                messagebox.showerror("Invalid", "This date and time is already booked.")
                return

            # Save appointment
            cur.execute(
                "INSERT INTO appointments (patient_id, treatment_id, appt_datetime, status) VALUES (%s,%s,%s,'Scheduled')",
                (patient_id, treatment_id, appt_dt)
            )
            self.db.commit()
            win.destroy()
            self.refresh_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ================= MARK COMPLETED + AUTO INVOICE =================
    def mark_completed(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showwarning("Select", "Select an appointment.")

        item = self.tree.item(sel[0])["values"]
        appt_id, status = item[0], item[4]

        if status != "Scheduled":
            return

        if not messagebox.askyesno("Confirm", "Mark appointment as completed?"):
            return

        cur = self.db.cursor

        # Mark completed
        cur.execute("UPDATE appointments SET status='Completed' WHERE id=%s", (appt_id,))

        # Prevent duplicate invoice
        cur.execute("SELECT id FROM invoices WHERE appointment_id=%s", (appt_id,))
        if not cur.fetchone():
            # Fetch patient_id and treatment_id
            cur.execute("SELECT patient_id, treatment_id FROM appointments WHERE id=%s", (appt_id,))
            appt_data = cur.fetchone()
            if not appt_data:
                messagebox.showerror("Error", "Appointment data not found.")
                return

            patient_id = appt_data["patient_id"]
            treatment_id = appt_data["treatment_id"]

            # Fetch treatment price
            cur.execute("SELECT price FROM treatments WHERE id=%s", (treatment_id,))
            treatment_data = cur.fetchone()
            if not treatment_data:
                messagebox.showerror("Error", "Treatment data not found.")
                return

            amount = treatment_data["price"]

            cur.execute("""
                INSERT INTO invoices
                (patient_id, appointment_id, treatment_id, amount, status, created_at)
                VALUES (%s, %s, %s, %s, 'Unpaid', NOW())
            """, (patient_id, appt_id, treatment_id, amount))

        self.db.commit()
        self.refresh_data()

    # ================= CANCEL =================
    def cancel_appt(self):
        sel = self.tree.selection()
        if not sel:
            return
        appt_id = self.tree.item(sel[0])["values"][0]
        self.db.cursor.execute(
            "UPDATE appointments SET status='Cancelled' WHERE id=%s", (appt_id,)
        )
        self.db.commit()
        self.refresh_data()

    # ================= DELETE =================
    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        appt_id = self.tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", "Delete this appointment?"):
            self.db.cursor.execute("DELETE FROM appointments WHERE id=%s", (appt_id,))
            self.db.commit()
            self.refresh_data()