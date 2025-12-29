from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import PINAuthenticationForm

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import user_passes_test
from .forms import PINAuthenticationForm

def redirect_if_authenticated(user):
    """Redirect logged-in users to the menu page."""
    return not user.is_authenticated

@user_passes_test(redirect_if_authenticated, login_url='menu')
def pin_login_view(request):
    form = PINAuthenticationForm(request=request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('menu')  # Redirect to the menu page after login
    return render(request, 'users/pin_login.html', {'form': form})

@user_passes_test(redirect_if_authenticated, login_url='menu')
def index(request):
    return render(request, 'index.html')

def logout_view(request):
    logout(request)
    return redirect('index')  # Redirect to the index page after logout