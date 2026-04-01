import qrcode
import io
import base64

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages

from .models import MedicalRecord, LabResult, Vaccination
from .forms import MedicalRecordForm, LabResultForm, VaccinationForm


@login_required
def dashboard(request):
    record, created = MedicalRecord.objects.get_or_create(patient=request.user)

    if request.method == "POST":
        form = MedicalRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Dossier médical mis à jour.")
            return redirect("medical_records:dashboard")
    else:
        form = MedicalRecordForm(instance=record)

    lab_results = record.lab_results.all()
    vaccinations = record.vaccinations.all()

    return render(request, "medical_records/dashboard.html", {
        "record": record,
        "form": form,
        "lab_results": lab_results,
        "vaccinations": vaccinations,
    })


@login_required
def generate_qr(request):
    record, _ = MedicalRecord.objects.get_or_create(patient=request.user)
    url = request.build_absolute_uri(
        reverse("medical_records:public_record", args=[record.id])
    )
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1647b6", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
    return render(request, "medical_records/qrcode.html", {
        "qr_base64": qr_base64,
        "record": record,
    })


def public_record(request, record_id):
    record = get_object_or_404(MedicalRecord, id=record_id)
    lab_results = record.lab_results.all()
    vaccinations = record.vaccinations.all()
    return render(request, "medical_records/public_record.html", {
        "record": record,
        "lab_results": lab_results,
        "vaccinations": vaccinations,
    })


@login_required
def add_lab_result(request):
    record, _ = MedicalRecord.objects.get_or_create(patient=request.user)

    if request.method == "POST":
        form = LabResultForm(request.POST, request.FILES)
        if form.is_valid():
            lab = form.save(commit=False)
            lab.record = record
            lab.save()
            messages.success(request, "Analyse ajoutée avec succès.")
            return redirect("medical_records:dashboard")
    else:
        form = LabResultForm()

    return render(request, "medical_records/add_lab.html", {"form": form})


@login_required
def add_vaccination(request):
    record, _ = MedicalRecord.objects.get_or_create(patient=request.user)

    if request.method == "POST":
        form = VaccinationForm(request.POST)
        if form.is_valid():
            vaccine = form.save(commit=False)
            vaccine.record = record
            vaccine.save()
            messages.success(request, "Vaccination ajoutée avec succès.")
            return redirect("medical_records:dashboard")
    else:
        form = VaccinationForm()

    return render(request, "medical_records/add_vaccine.html", {"form": form})
