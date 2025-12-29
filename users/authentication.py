from django.contrib.auth.backends import ModelBackend
from .models import User

class PINBackend(ModelBackend):
    def authenticate(self, request, username=None, pin=None):
        if not pin:
            return None
        try:
            # Get the user with the specific PIN value
            users = User.objects.filter(pin__isnull=False)
            for user in users:
                if user.check_pin(pin):
                    print(f"User found: {user.username}")  # Debugging line
                    return user
            return None
        except User.DoesNotExist:
            return None

    def get_user(self, username):
        try:
            return User.objects.get(pk=username)
        except User.DoesNotExist:
            return None