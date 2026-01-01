from django.urls import path, include   
from . import views

app_name = 'login'
urlpatterns = [
    path('login_app', views.login_view, name='login_app'),
    path('logout/<account_id>', views.logout_view, name='logout'),
]
