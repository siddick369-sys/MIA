from django.contrib import admin

from .models import Appointment, Clinic, Doctor, TimeSlot


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "created_at")
    search_fields = ("name", "address")


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("__str__", "clinic", "specialty", "consultation_fee")
    list_filter = ("specialty", "clinic")
    search_fields = ("user__first_name", "user__last_name", "specialty")


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("doctor", "day_of_week", "start_time", "end_time", "is_available")
    list_filter = ("day_of_week", "is_available", "doctor")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "date", "time_slot", "status", "created_at")
    list_filter = ("status", "date")
    search_fields = ("patient__first_name", "patient__last_name", "doctor__user__last_name")
    readonly_fields = ("created_at", "updated_at")
