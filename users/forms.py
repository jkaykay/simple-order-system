from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, UsernameField
from .models import User
from django.contrib.auth.hashers import make_password, check_password
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate

User = get_user_model()

class PINAuthenticationForm(forms.Form):
    pin = forms.CharField(
        label=_("PIN"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'autocomplete': 'current-pin',
            'class': 'login-form-field',}),
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        pin = self.cleaned_data.get('pin')

        if pin:
            self.user_cache = authenticate(self.request, pin=pin)
            if self.user_cache is None:
                raise forms.ValidationError(
                    _("Invalid PIN"),
                    code='invalid_login',
                )
        else:
            raise forms.ValidationError(
                _("PIN required."),
                code='incomplete_login',
            )

        return self.cleaned_data

    def get_user(self):
        return self.user_cache


class CustomUserCreationForm(forms.ModelForm):
    pin = forms.CharField(
        label="PIN",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-pin'}),
        required=True,
        help_text="Required for regular users."
    )

    class Meta:
        model = User
        fields = ("username", "pin")  # Only include username and pin

    def clean_pin(self):
        pin = self.cleaned_data.get("pin")
        if not pin:
            raise forms.ValidationError("PIN is required.")
        return make_password(pin)  # Hash the PIN before saving

    def save(self, commit=True):
        user = super().save(commit=False)
        user.pin = self.cleaned_data['pin']  # Save the hashed PIN
        if commit:
            user.save()
        return user