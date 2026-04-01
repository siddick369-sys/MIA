import uuid
from django.db import models
from django.conf import settings


class Clinic(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Nom de la clinique", max_length=200)
    address = models.TextField("Adresse")
    phone = models.CharField(max_length=20, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "clinics"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doctor_profile")
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name="doctors")
    specialty = models.CharField("Spécialité", max_length=100)
    consultation_fee = models.DecimalField("Frais de consultation (FCFA)", max_digits=10, decimal_places=0, default=0)

    class Meta:
        db_table = "doctors"
        ordering = ["user__last_name"]

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialty}"


class TimeSlot(models.Model):
    DAY_CHOICES = [
        (0, "Lundi"), (1, "Mardi"), (2, "Mercredi"),
        (3, "Jeudi"), (4, "Vendredi"), (5, "Samedi"), (6, "Dimanche"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="time_slots")
    day_of_week = models.IntegerField("Jour", choices=DAY_CHOICES)
    start_time = models.TimeField("Début")
    end_time = models.TimeField("Fin")
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = "time_slots"
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.get_day_of_week_display()} {self.start_time}-{self.end_time}"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("confirmed", "Confirmé"),
        ("cancelled", "Annulé"),
        ("completed", "Terminé"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="appointments")
    date = models.DateField("Date du rendez-vous")
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE, related_name="appointments")
    reason = models.TextField("Motif de consultation", blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments"
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"RDV: {self.patient.get_full_name()} → Dr. {self.doctor.user.get_full_name()} ({self.date})"
