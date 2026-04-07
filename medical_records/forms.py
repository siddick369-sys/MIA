from django import forms
from .models import MedicalRecord, LabResult, Vaccination


INPUT_CLASS = (
    "w-full h-14 px-4 bg-surface-container-highest rounded-xl border-none "
    "focus:ring-2 focus:ring-primary focus:bg-surface-container-lowest "
    "transition-all font-body text-sm text-on-surface placeholder:text-outline/60"
)


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = [
            "blood_type",
            "allergies",
            "chronic_conditions",
            "emergency_contact",
            "emergency_phone",
        ]
        widgets = {
            "blood_type": forms.Select(attrs={"class": INPUT_CLASS}),
            "allergies": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 3}),
            "chronic_conditions": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 3}),
            "emergency_contact": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "emergency_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
        }


class LabResultForm(forms.ModelForm):
    class Meta:
        model = LabResult
        fields = [
            "title",
            "result_text",
            "lab_name",
            "date_performed",
            "document",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "result_text": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 4}),
            "lab_name": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "date_performed": forms.DateInput(attrs={"class": INPUT_CLASS, "type": "date"}),
            "document": forms.ClearableFileInput(attrs={"class": INPUT_CLASS}),
        }


class VaccinationForm(forms.ModelForm):
    class Meta:
        model = Vaccination
        fields = [
            "vaccine_name",
            "dose_number",
            "date_administered",
            "administered_by",
            "next_dose_date",
        ]
        widgets = {
            "vaccine_name": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "dose_number": forms.NumberInput(attrs={"class": INPUT_CLASS}),
            "date_administered": forms.DateInput(attrs={"class": INPUT_CLASS, "type": "date"}),
            "administered_by": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "next_dose_date": forms.DateInput(attrs={"class": INPUT_CLASS, "type": "date"}),
        }
