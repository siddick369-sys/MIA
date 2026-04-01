from django.urls import path
from . import views

app_name = "booking"

urlpatterns = [
    path("", views.clinic_list, name="clinics"),
    path("clinic/<uuid:pk>/", views.clinic_detail, name="clinic_detail"),
    path("doctor/<uuid:pk>/slots/", views.doctor_slots, name="doctor_slots"),
    path("book/<uuid:slot_id>/", views.book_appointment, name="book"),
    path("my-appointments/", views.my_appointments, name="my_appointments"),
    path("cancel/<uuid:pk>/", views.cancel_appointment, name="cancel"),
]
