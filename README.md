# Job Portal Website - Django Project

A complete Job Portal Website built with Django, SQLite, Bootstrap 5, and Django Template Engine.

## Features

- Role-based Authentication (User, Employer, Admin)
- Job Posting & Management
- Job Search & Application
- Responsive UI with Bootstrap 5
- Django Admin Panel

## Setup Instructions

### Step 1: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Create Superuser

```bash
python manage.py createsuperuser
```

### Step 5: Run Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

## Project Structure

```
jobportal/
├── manage.py
├── requirements.txt
├── db.sqlite3
├── jobportal/          # Main project directory
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── jobs/               # Main app
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
└── templates/          # Base templates
└── static/             # Global static files
```

