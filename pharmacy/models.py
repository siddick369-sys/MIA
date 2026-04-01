import uuid
from django.db import models
from django.conf import settings


class Pharmacy(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Nom de la pharmacie", max_length=200)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pharmacies"
    )
    address = models.TextField("Adresse")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_on_duty = models.BooleanField("De garde", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "pharmacies"
        verbose_name_plural = "Pharmacies"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Medication(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Nom du médicament", max_length=200)
    generic_name = models.CharField("DCI / Nom générique", max_length=200, blank=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    requires_prescription = models.BooleanField("Ordonnance requise", default=False)

    class Meta:
        db_table = "medications"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Stock(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pharmacy = models.ForeignKey(Pharmacy, on_delete=models.CASCADE, related_name="stocks")
    medication = models.ForeignKey(Medication, on_delete=models.CASCADE, related_name="stocks")
    quantity = models.PositiveIntegerField(default=0)
    price = models.DecimalField("Prix (FCFA)", max_digits=10, decimal_places=0, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "stocks"
        unique_together = ["pharmacy", "medication"]

    def __str__(self):
        return f"{self.medication.name} - {self.pharmacy.name} ({self.quantity})"
