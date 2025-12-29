# settings_secret_template.py
# Copy this file to settings_secret.py and update with your actual values

# Generate a new secret key using:
# python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
DJANGO_SECRET_KEY = "your-secret-key-here"

# Add other sensitive settings below as needed:
# DATABASE_PASSWORD = "your-database-password"
# EMAIL_HOST_PASSWORD = "your-email-password" 
# API_KEYS = {
#     "service_name": "your-api-key"
# }