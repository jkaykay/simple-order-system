"""
URL configuration for orders project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from orders import views  # Import orders views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('bossman/login/', auth_views.LoginView.as_view(
        template_name='admin/bossman-login.html',
        next_page='bossman/'
    ), name='bossman-login'),

    path('bossman/', admin.site.urls, name='admin:index'),


    path('', views.index, name='index'),  # Home page
    path('login/', views.pin_login_view, name='pin_login'),  # Login page
    path('logout/', views.logout_view, name='logout'),  # Logout page

    path('orders/delete/<uuid:order_group>/', views.delete_order_group, name='delete_order_group'),
    path('manage/', views.manage_orders, name='manage_orders'),
    path('toggle-status/<int:order_id>/', views.toggle_order_status, name='toggle_order_status'),

    path('menu/', views.menu_view, name='menu'),
    path('order/confirm/', views.order_confirmation, name='order_confirmation'),
    path('order/submit/', views.submit_order, name='submit_order'),
    path('orders/', views.user_orders, name='user_orders'),
    path('orders/edit/<int:order_id>/', views.edit_order, name='edit_order'),
]
