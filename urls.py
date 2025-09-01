from django.urls import path
from .views import profile, signup_view, login_view, logout_view, currency_rate, signup_success

urlpatterns = [
    path('profile', profile, name='profile'),
    path('', currency_rate, name='currency_rate'),
    path('signup', signup_view, name='signup'),
    path('login', login_view, name='login'),
    path('logout', logout_view, name='logout'),
    path('success', signup_success, name='success'),
]