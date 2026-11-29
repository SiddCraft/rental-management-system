# Rental Management System

A lightweight Django‑based web application for managing properties, tenants, rental applications, agreements, and payments.

## Key Features
- Role‑based authentication for **admin** and **tenant** users
- Property catalogue with photos and details
- Tenant management (profile, contact information)
- Rental application submission and admin approval workflow
- Rental agreement creation and tracking
- Rent payment ledger and simple reporting dashboard
- No real payment gateway integration – payments are recorded manually for demo/testing purposes

## Tech Stack
- **Python 3.11**
- **Django** (full‑stack web framework)
- **SQLite** (default) or **MySQL** (via environment variables)
- HTML, CSS, JavaScript, **Bootstrap 5** for UI

## Installation & Local Setup
```bash
# Clone the repository (if not already cloned)
git clone https://github.com/SiddCraft/rental-management-system.git
cd rental-management-system

# Create a virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Create a .env file (copy from .env.example) and set your own values
cp .env.example .env
# Edit .env to configure DB credentials, DEBUG, etc.

# Apply migrations and create a superuser
python manage.py migrate
python manage.py createsuperuser

# Run the development server
python manage.py runserver
```

## Running the Project
Open your browser and navigate to `http://127.0.0.1:8000/`. Log in with the admin account you created to access the admin dashboard, or use a tenant account to view tenant‑specific pages.
## Project Links

- **Live Demo (Render):** https://rental-management-system-phqo.onrender.com
- **Local Demo (Development):** http://127.0.0.1:8000/
- **GitHub Repository:** https://github.com/SiddCraft/rental-management-system

> **Note:** The local demo requires the project to be installed and the Django development server to be running on your computer.

## Notes
- Payment tracking is stored in the database for demonstration; no external payment gateway is integrated.

---
**Author:** SiddCraft (GitHub: https://github.com/SiddCraft/rental-management-system)
