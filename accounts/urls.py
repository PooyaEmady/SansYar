from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


# Namespace for account-related URLs
app_name = 'accounts'


urlpatterns = [

    # User registration
    path('register/', views.register_view, name='register'),

    # User login using Django's built-in view
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html'
        ),
        name='login'
    ),

    # User logout using Django's built-in view
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # User profile
    path('profile/', views.profile_view, name='profile'),
    
    # Edit user profile
    path(
    'profile/edit/',
    views.profile_edit_view,
    name='profile_edit'
    ),

]
