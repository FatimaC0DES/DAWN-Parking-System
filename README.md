# DAWN LT. – Parking Management System for Galaxy Backbone Abuja

web-based parking management system for managing parking spaces, reservations, payments, and vehicle activities.

# Features

# Customer
- register and log in.
- add, view, and manage registered vehicles.
- browse available garages, floors, and parking spaces.
- book parking spaces and make online payments.
- view and manage reservations.
- cancel eligible reservations and print receipts.

# Administrator
- manage users and parking attendants.
- manage garages, floors, and parking spaces.
- set and manage parking rates.
- view payments and revenue.

# Parking Attendant
- create reservations for registered and walk-in customers.
- check in and check out vehicles.
- view personal activity records.

# How to Run Locally

project is not currently deployed. Follow  steps to download and run  on your computer.

# 1. Prerequisites
- Python 3.10 or later
- Git

# 2. Clone Repo

in terminal run:

```bash
git clone https://github.com/FatimaC0DES/DAWN-Parking-System.git
```

in the project folder:

```bash
cd DAWN-Parking-System
```

# 3. Create and Activate a Virtual Environment

**windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

# 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up  Database

run database migrations:

```bash
flask --app app db upgrade
```

application uses SQLite, so no separate database server is required.

### 6. Create an Administrator Account

Run:

```bash
flask --app app create-admin
```

enter the administrator's details.

### 7. Start the Application

```bash
python app.py
```

in browser and visit:

```text
http://127.0.0.1:5000
```

## Techn Stack

-Python, Flask   Flask-Login, Flask-SQLAlchemy, Flask-Migrate & Alembic, SQLite   Database   HTML  CSS JavaScript Jinja2   Git & GitHub 
