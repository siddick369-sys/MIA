import uuid
from django.db import models
from django.conf import settings


class MedicalRecord(models.Model):
    BLOOD_TYPES = [
        ("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"),
        ("AB+", "AB+"), ("AB-", "AB-"), ("O+", "O+"), ("O-", "O-"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="medical_record"
    )
    blood_type = models.CharField("Groupe sanguin", max_length=5, choices=BLOOD_TYPES, blank=True)
    allergies = models.TextField("Allergies connues", blank=True)
    chronic_conditions = models.TextField("Maladies chroniques", blank=True)
    emergency_contact = models.CharField("Contact d'urgence", max_length=100, blank=True)
    emergency_phone = models.CharField("Téléphone d'urgence", max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "medical_records"

    def __str__(self):
        return f"Dossier de {self.patient.get_full_name()}"


class LabResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name="lab_results")
    title = models.CharField("Titre de l'analyse", max_length=200)
    result_text = models.TextField("Résultats")
    lab_name = models.CharField("Laboratoire", max_length=200, blank=True)
    date_performed = models.DateField("Date de l'analyse")
    document = models.FileField("Document (PDF)", upload_to="lab_results/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "lab_results"
        ordering = ["-date_performed"]

    def __str__(self):
        return f"{self.title} - {self.date_performed}"


class Vaccination(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name="vaccinations")
    vaccine_name = models.CharField("Nom du vaccin", max_length=200)
    dose_number = models.PositiveIntegerField("Dose N°", default=1)
    date_administered = models.DateField("Date d'administration")
    administered_by = models.CharField("Administré par", max_length=200, blank=True)
    next_dose_date = models.DateField("Prochaine dose", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "vaccinations"
        ordering = ["-date_administered"]

    def __str__(self):
        return f"{self.vaccine_name} (Dose {self.dose_number})"
