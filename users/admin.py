from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User
from .forms import CustomUserCreationForm

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User
from .forms import CustomUserCreationForm
from django.contrib.auth.hashers import make_password

class UserAdmin(BaseUserAdmin):
    # Define the fields to display in the admin list view
    list_display = ('username', 'is_staff', 'is_superuser')
    list_filter = ('is_staff', 'is_superuser', 'is_active')

    # Define the fields to display in the admin detail view
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('pin',)}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    # Define the fields to display when creating a new user
    add_form = CustomUserCreationForm
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'pin', 'is_staff'),
        }),
    )

    def get_fieldsets(self, request, obj=None):
        """
        Dynamically control the fields displayed on the 'Change User' page.
        - Hide the password field for regular users.
        - Allow PIN resetting for regular users when logged in as a superuser.
        """
        fieldsets = super().get_fieldsets(request, obj)
        if obj and not obj.is_staff and not obj.is_superuser:  # Regular user
            if request.user.is_superuser:
                # Allow PIN resetting for regular users when logged in as a superuser
                return (
                    (None, {'fields': ('username',)}),
                    (_('Personal info'), {'fields': ('pin',)}),
                    (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
                )
            else:
                # Hide password and PIN fields for non-superusers
                return (
                    (None, {'fields': ('username',)}),
                    (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
                )
        return fieldsets

    def save_model(self, request, obj, form, change):
        """
        Allow PIN resetting only for superusers.
        Prevent non-superusers from modifying superusers.
        """
        if 'pin' in form.changed_data and not request.user.is_superuser:
            raise ValueError("Only superusers can reset PINs.")
        if obj.is_superuser and not request.user.is_superuser:
            raise ValueError("Non-superusers cannot modify superusers.")
        super().save_model(request, obj, form, change)

# Register the customized UserAdmin
admin.site.register(User, UserAdmin)