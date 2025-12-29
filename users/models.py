from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.hashers import make_password, check_password  # Import hashers

class UserManager(BaseUserManager):
    """Define a model manager for User model with no username field."""

    use_in_migrations = True

    def _create_user(self, username, pin, password, **extra_fields):
        """Create and save a User with the given username, email and password."""
        if not username:
            raise ValueError('The given username must be set')
        user = self.model(username=username, **extra_fields)
        if pin:
            user.pin = pin  # Set pin directly (hashed later)
        if password:  # Only set password if provided
            user.set_password(password)  # Use set_password for hashing
        user.save(using=self._db)
        return user

    def create_user(self, username, pin=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(username, pin, password, **extra_fields)

    def create_superuser(self, username, password, **extra_fields):
        """Create and save a SuperUser with the given username and password."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(username, None, password, **extra_fields) #Pin not required for superuser


class User(AbstractUser):
    username = models.CharField(
        _('username'),
        max_length=150,
        unique=True,
        help_text=_('Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'),
        error_messages={
            'unique': _("A user with that username already exists."),
        },
        primary_key=True,
    )
    pin = models.CharField(_('PIN'), max_length=128, blank=True, null=True, unique=True) # Store hashed PIN
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []  

    objects = UserManager()

    def save(self, *args, **kwargs):
        if self.pin and not self.pin.startswith('pbkdf2_sha256$'):
            # Hash the PIN only when it's being set or updated
            self.pin = make_password(self.pin, hasher='pbkdf2_sha256') #Hash Pin
        super().save(*args, **kwargs)

    def check_pin(self, pin):
        """Checks if provided pin matches the stored hashed pin."""
        if not self.pin:
            return False
        return check_password(pin.strip(), self.pin)