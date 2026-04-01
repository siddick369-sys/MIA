from django.contrib import admin
from .models import MedicalRecord, LabResult, Vaccination


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ("patient", "blood_type", "emergency_contact", "updated_at")
    search_fields = ("patient__first_name", "patient__last_name", "blood_type")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = ("title", "record", "lab_name", "date_performed")
    list_filter = ("date_performed",)
    search_fields = ("title", "lab_name")
    readonly_fields = ("id", "created_at")


@admin.register(Vaccination)
class VaccinationAdmin(admin.ModelAdmin):
    list_display = ("vaccine_name", "record", "dose_number", "date_administered")
    list_filter = ("date_administered",)
    search_fields = ("vaccine_name", "administered_by")
    readonly_fields = ("id", "created_at")
