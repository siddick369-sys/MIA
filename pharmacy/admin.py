from django.contrib import admin
from .models import Pharmacy, Medication, Stock


@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "is_on_duty", "created_at")
    list_filter = ("is_on_duty",)
    search_fields = ("name", "address")


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = ("name", "generic_name", "category", "requires_prescription")
    list_filter = ("category", "requires_prescription")
    search_fields = ("name", "generic_name")


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ("medication", "pharmacy", "quantity", "price", "updated_at")
    list_filter = ("pharmacy",)
    search_fields = ("medication__name", "pharmacy__name")
