# SansYar

SansYar is a gym management system built with Django and PostgreSQL.

## Requirements
- Python 3.12+
- PostgreSQL 16+
- Git

## Installation

### 1. Clone repository
git clone https://github.com/PooyaEmady/SansYar.git
cd SansYar

### 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Configure environment
cp .env.example .env

Edit .env and enter your database credentials.

### 5. Create database
Create a PostgreSQL database and user using the credentials in .env.

### 6. Apply migrations
python manage.py migrate

### 7. Create administrator
python manage.py createsuperuser

### 8. Run server
python manage.py runserver

Admin panel: http://127.0.0.1:8000/admin/
