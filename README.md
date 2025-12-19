# Dental Clinic Management System (Python + Tkinter + MySQL/XAMPP)

This is a minimal, functional template of a Dental Clinic Management System built with Python (Tkinter) and MySQL.
It includes: login, treatments, patients, appointments, invoices/billing and a simple dashboard.

## Quick setup (Windows / XAMPP)
1. Start XAMPP and ensure MySQL is running.
2. Edit `config/db_config.py` and set your MySQL credentials (host, user, password).
3. Open the project in VS Code.
4. Create a Python virtual environment and install requirements:
   ```
   python -m venv venv
   venv\Scripts\activate   # windows
   pip install -r requirements.txt
   ```
5. Run the app:
   ```
   python main.py
   ```
6. Default seed admin account is: **admin / admin123**

## Notes
- The project automatically creates the database `dental_clinic_db` and required tables on first run.
- This is a starting template. You can extend features (report printing, PDF receipts, improved UI, validations, etc.).
# Serenity Dental Clinic - Patient Management System

A desktop-based Patient Management System for Serenity Dental Clinic, built with **Python** and **Tkinter**, integrated with **MySQL** for database management. This system allows clinic staff to manage patient records efficiently with CRUD operations, search, sorting, and a user-friendly interface.

---

## Table of Contents

- [Features](#features)  
- [Technologies Used](#technologies-used)  
- [Framework / Tools](#framework--tools)  
- [Installation](#installation)  
- [Database Setup](#database-setup)  
- [Usage](#usage)  
- [Folder Structure](#folder-structure)  
- [Screenshots](#screenshots)  
- [License](#license)

---

## Features


# Login System

 # -Secure username/password authentication
 # -“Show Password” toggle
#  -Clean and modern login interface

# Dashboard Overview

# Total Patients
# Upcoming Appointments
# Pending Invoices
# Total Treatments
# Quick patient search
# Auto-refresh system statistics

# Patient Management

 # Add, edit, delete, and view patient information
 # Search by name, address, or contact
 # Sorting and organized table display
 # Input validation and error handling

# Appointment Management

# Book and manage appointments
# Prevent overlapping schedules
# Integrates with patients and treatments

# Treatment Management

# Manage all treatment options
# Set name, description, and price
# Auto-link treatments to appointments and invoices

# Invoices & Billing

# Generate invoices for treatments
# Mark invoices as Paid/Unpaid
# View full billing history
# Automatically filled patient & treatment details

 Automatic DB Setup

System auto-creates:

Database dental_clinic_db

All required tables

No manual SQL import needed ##

---

## Technologies Used

- **Python 3.x** – programming language  
- **Tkinter** – frontend GUI framework  
- **ttk** – styled Treeview component for tables  
- **MySQL** – relational database management system  
- **mysql-connector-python / PyMySQL** – Python library to connect to MySQL  
- **OOP Principles**: Encapsulation, Abstract Base Classes  

---

## Framework / Tools

| Component          | Tool / Framework            | Purpose |
|-------------------|----------------------------|---------|
| Frontend / GUI     | Tkinter + ttk             | Design the application interface |
| Backend / Logic   | Python 3.x                | Handles CRUD operations, sorting, searching,    validation |
| Database          | MySQL (XAMPP)             | Store patient records |
| Database Connector | mysql-connector-python / PyMySQL | Connect Python to MySQL |
| IDE / Editor      | VS Code / PyCharm / IDLE  | Code editing and debugging |

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/serenity-dental.git
cd serenity-dental
