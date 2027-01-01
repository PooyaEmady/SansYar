from django.urls import path
from . import views

app_name = "reservations"
urlpatterns = [
    path("reserve/<int:session_id>/", views.reserve_session, name="reserve"),
    path("mine/", views.my_reservations, name="my_reservations"),
    path("cancel/<int:reservation_id>/", views.cancel, name="cancel"),
]