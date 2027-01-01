from django.contrib import admin
from django.urls import path, include


# Main URL configuration
urlpatterns = [

    # Django administration panel
    path('admin/', admin.site.urls),

    # Include account application URLs
    path('accounts/', include('accounts.urls')),
    path("reservations/",include("reservations.urls")),
    path("payments/",include("payments.urls")),
]
