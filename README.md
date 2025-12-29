# Restaurant Order Management System

A Django-based restaurant order management system.

## Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/jkaykay/simple-order-system
```

### 2. Create a virtual environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup secret settings
```bash
# Copy the template file
cp settings/settings_secret_template.py settings/settings_secret.py
```

Then edit `settings/settings_secret.py` and replace `"your-secret-key-here"` with a new Django secret key.

**Generate a new secret key:**
```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

### 5. Setup the database
```bash
python manage.py migrate
```
### Note: This app is designed to work with the pre-installed sqlite3 of Django. 

### 6. Create a superuser (optional)
```bash
python manage.py createsuperuser
```

### 7. Run the development server
```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Project Structure

- `orders/` - Main application for order management
- `users/` - User authentication and management
- `settings/` - Django settings (split configuration)
- `templates/` - HTML templates
- `static/` - Static files (CSS, JS, images)
- `staticfiles/` - Collected static files (generated)

## Important Security Notes

- Never commit `settings/settings_secret.py` to version control
- Always use a unique secret key for each deployment
- Review all sensitive information before committing
- App uses pin-based authentication (which is very insecure). 
