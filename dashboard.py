import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from modules.treatments import TreatmentsPage
from modules.patients import PatientsPage
from modules.appointments import AppointmentsPage
from modules.invoices import InvoicesPage
import abc

# =================TOOLTIP CLASS=================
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

# ================= BASE DASHBOARD =================
class BaseDashboard(tk.Frame, abc.ABC):
    def __init__(self, parent, controller):
        super().__init__(parent, bg='#ffffff')
        self._controller = controller
        self._db = controller.db

    @property
    def controller(self):
        return self._controller

    @property
    def db(self):
        return self._db

    @abc.abstractmethod
    def refresh_stats(self):
        pass


# ================= DASHBOARD =================
class Dashboard(BaseDashboard):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        self.controller.state('zoomed')

        # ================= SIDEBAR =================
        sidebar = tk.Frame(self, bg='#2e8b57', width=280)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text='🦷', font=('Arial', 48),
                 bg='#2e8b57', fg='white').pack(pady=(30, 10))
        tk.Label(sidebar, text='Serenity Dental Clinic',
                 bg='#2e8b57', fg='white',
                 font=('Arial', 16, 'bold')).pack(pady=(0, 5))
        tk.Label(sidebar, text='Management System',
                 bg='#2e8b57', fg='#e0f7fa',
                 font=('Arial', 12, 'italic')).pack(pady=(0, 30))

        # Sidebar buttons with tooltips
        dash_btn = self.create_sidebar_button(sidebar, '🏠 Dashboard', self.show_dashboard_home)
        Tooltip(dash_btn, "Go to main dashboard view")

        treat_btn = self.create_sidebar_button(sidebar, '🩺 Treatments', lambda: self.show_page("treatments"))
        Tooltip(treat_btn, "Manage dental treatments")

        pat_btn = self.create_sidebar_button(sidebar, '👥 Patients', lambda: self.show_page("patients"))
        Tooltip(pat_btn, "View and manage patient records")

        appt_btn = self.create_sidebar_button(sidebar, '📅 Appointments', lambda: self.show_page("appointments"))
        Tooltip(appt_btn, "Schedule and view appointments")

        inv_btn = self.create_sidebar_button(sidebar, '💳 Invoices', lambda: self.show_page("invoices"))
        Tooltip(inv_btn, "Handle billing and invoices")

        logout_btn = tk.Button(
            sidebar,
            text='🚪 Logout',
            command=self.confirm_logout,
            bg='#dc3545',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief='raised',
            bd=2,
            padx=15,
            pady=8
        )
        logout_btn.pack(pady=50, side='bottom')
        Tooltip(logout_btn, "Log out of the system")

        # ================= CONTENT =================
        self.content = tk.Frame(self, bg='#f8f9fa')
        self.content.pack(side='right', expand=True, fill='both')

        # ================= HOME =================
        self.home = tk.Frame(self.content, bg='#f8f9fa')
        self.home.place(relx=0, rely=0, relwidth=1, relheight=1)

        header = tk.Frame(self.home, bg='#2e8b57', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(header, text='🦷 Welcome to Serenity Dental Clinic Dashboard',
                 font=('Arial', 20, 'bold'),
                 bg='#2e8b57', fg='white').pack(side='left', padx=30, pady=20)
        tk.Label(header, text=f"Date: {datetime.now().strftime('%B %d, %Y')}",
                 font=('Arial', 12),
                 bg='#2e8b57', fg='#e0f7fa').pack(side='right', padx=30, pady=20)

        main = tk.Frame(self.home, bg='#f8f9fa', padx=25, pady=25)
        main.pack(expand=True, fill='both')

        stats = tk.Frame(main, bg='#f8f9fa')
        stats.pack(fill='x', pady=(0, 25))

        self.stats_labels = {}
        self.create_stat_card(stats, '👥 Total Patients', self.get_total_patients(), row=0, col=0)
        self.create_stat_card(stats, '📅 Upcoming Appointments', self.get_upcoming_appointments(), row=0, col=1)
        self.create_stat_card(stats, '💳 Pending Invoices', self.get_pending_invoices(), row=1, col=0)
        self.create_stat_card(stats, '🩺 Total Treatments', self.get_total_treatments(), row=1, col=1)

        # ================= SYSTEM SUMMARY SECTION =================
        summary_frame = tk.Frame(main, bg='#f8f9fa')
        summary_frame.pack(fill='both', expand=True, pady=(0, 25))

        tk.Label(summary_frame, text='📊 System Summary',
                 font=('Arial', 18, 'bold'),
                 bg='#f8f9fa', fg='#2e8b57').pack(anchor='w', pady=(0, 15))

        summary_text = tk.Text(summary_frame, height=8, wrap='word', bg='white', relief='flat', padx=10, pady=10, font=('Arial', 12))
        summary_text.pack(fill='both', expand=True)
        summary_text.insert('1.0', 
            "Welcome to the Serenity Dental Clinic Management System!\n\n"
            "This dashboard provides an overview of key metrics and system status. "
            "Monitor patient counts, appointments, invoices, and treatments to ensure smooth operations.\n\n"
            "Quick Tips:\n"
            "- Regularly refresh stats for the latest data.\n"
            "- Use the sidebar to navigate to specific modules.\n"
            "- Ensure all appointments are scheduled within clinic hours (8 AM - 5 PM).\n"
            "- Keep patient records up-to-date for better care.\n\n"
            "For assistance, contact system support."
        )
        summary_text.config(state='disabled')  # Make it read-only

        refresh_btn = tk.Button(summary_frame, text='🔄 Refresh Stats', bg='#6c757d', fg='white',
                                font=('Arial', 12, 'bold'), padx=15, pady=8,
                                command=self.refresh_stats)
        refresh_btn.pack(pady=10)
        Tooltip(refresh_btn, "Refresh dashboard statistics")

        footer = tk.Frame(self.home, bg='#2e8b57', height=40)
        footer.pack(fill='x')
        tk.Label(footer, text='© 2023 Serenity Dental Clinic | Dedicated to patient care and comfort',
                 bg='#2e8b57', fg='white', font=('Arial', 10)).pack(pady=5)

        # ================= PAGES =================
        self.pages = {
            "treatments": TreatmentsPage(self.content, self.db),
            "patients": PatientsPage(self.content, self.db),
            "appointments": AppointmentsPage(self.content, self.db),
            "invoices": InvoicesPage(self.content, self.db),
        }

        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_dashboard_home()

    # ================= NAV =================
    def show_dashboard_home(self):
        self.home.lift()

    def show_page(self, name):
        self.pages[name].lift()

    # ================= LOGOUT CONFIRMATION =================
    def confirm_logout(self):
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to log out?"):
            self.controller.show_frame("LoginPage")

    # ================= HELPERS =================
    def create_sidebar_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command,
                        bg='#1e6b47', fg='white',
                        font=('Arial', 12, 'bold'),
                        relief='flat', padx=15, pady=8)
        btn.pack(pady=5, fill='x', padx=10)
        return btn

    def create_stat_card(self, parent, title, value, row, col):
        card = tk.Frame(parent, bg='white', relief='raised', bd=2,
                        padx=20, pady=15)
        card.grid(row=row, column=col, padx=15, pady=10, sticky='nsew')
        parent.grid_columnconfigure(col, weight=1)
        parent.grid_rowconfigure(row, weight=1)
        tk.Label(card, text=title, font=('Arial', 14, 'bold'),
                 bg='white', fg='#2e8b57').pack(pady=(0, 5))
        lbl = tk.Label(card, text=value, font=('Arial', 22, 'bold'),
                       bg='white', fg='#007bff')
        lbl.pack()
        self.stats_labels[title] = lbl

    # ================= STATS =================
    def refresh_stats(self):
        self.stats_labels['👥 Total Patients'].config(text=self.get_total_patients())
        self.stats_labels['📅 Upcoming Appointments'].config(text=self.get_upcoming_appointments())
        self.stats_labels['💳 Pending Invoices'].config(text=self.get_pending_invoices())
        self.stats_labels['🩺 Total Treatments'].config(text=self.get_total_treatments())

    def _count(self, q):
        cur = self.db.cursor
        cur.execute(q)
        return cur.fetchone()['cnt']

    def get_total_patients(self):
        return self._count("SELECT COUNT(*) AS cnt FROM patients")

    def get_upcoming_appointments(self):
        return self._count("SELECT COUNT(*) AS cnt FROM appointments WHERE appt_datetime > NOW()")

    def get_pending_invoices(self):
        return self._count("SELECT COUNT(*) AS cnt FROM invoices WHERE status='Unpaid'")

    def get_total_treatments(self):
        return self._count("SELECT COUNT(*) AS cnt FROM treatments")