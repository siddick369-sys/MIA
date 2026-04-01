from django.urls import path
from . import views

app_name = "medical_records"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("qrcode/", views.generate_qr, name="generate_qr"),
    path("view/<uuid:record_id>/", views.public_record, name="public_record"),
    path("lab/add/", views.add_lab_result, name="add_lab"),
    path("vaccine/add/", views.add_vaccination, name="add_vaccine"),
]
