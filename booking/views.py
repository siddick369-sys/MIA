from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .models import Appointment, Clinic, Doctor, TimeSlot


def clinic_list(request):
    """List all clinics with search/filter support (HTMX-compatible)."""
    query = request.GET.get("q", "").strip()
    clinics = Clinic.objects.annotate(doctor_count=Count("doctors"))

    if query:
        clinics = clinics.filter(
            Q(name__icontains=query) | Q(address__icontains=query)
        )

    template = "booking/clinics.html"
    if request.headers.get("HX-Request"):
        template = "booking/_clinic_cards.html"

    return render(request, template, {"clinics": clinics, "query": query})


def clinic_detail(request, pk):
    """Show clinic info and its doctors. Click 1: Choose clinic."""
    clinic = get_object_or_404(Clinic, pk=pk)
    doctors = clinic.doctors.select_related("user").all()
    return render(
        request,
        "booking/clinic_detail.html",
        {"clinic": clinic, "doctors": doctors},
    )


def doctor_slots(request, pk):
    """Show available time slots for a doctor over the next 7 days.
    Click 2: Choose doctor/slot. HTMX loads slots dynamically per day.
    """
    doctor = get_object_or_404(Doctor.objects.select_related("user", "clinic"), pk=pk)

    today = date.today()
    days = []
    for i in range(7):
        d = today + timedelta(days=i)
        days.append({"date": d, "weekday": d.strftime("%a"), "day": d.strftime("%d/%m")})

    selected_date_str = request.GET.get("date")
    if selected_date_str:
        try:
            selected_date = date.fromisoformat(selected_date_str)
        except ValueError:
            selected_date = today
    else:
        selected_date = today

    day_of_week = selected_date.weekday()

    # Get slots for this day of week that are available
    slots = doctor.time_slots.filter(day_of_week=day_of_week, is_available=True)

    # Exclude slots that already have a non-cancelled appointment for the selected date
    booked_slot_ids = Appointment.objects.filter(
        doctor=doctor,
        date=selected_date,
        time_slot__in=slots,
    ).exclude(status="cancelled").values_list("time_slot_id", flat=True)

    available_slots = slots.exclude(pk__in=booked_slot_ids)

    context = {
        "doctor": doctor,
        "days": days,
        "selected_date": selected_date,
        "slots": available_slots,
    }

    if request.headers.get("HX-Request") and selected_date_str:
        return render(request, "booking/_slots_grid.html", context)

    return render(request, "booking/doctor_slots.html", context)


@login_required
def book_appointment(request, slot_id):
    """Click 3: Confirm booking. Show confirmation form and process it."""
    slot = get_object_or_404(
        TimeSlot.objects.select_related("doctor__user", "doctor__clinic"),
        pk=slot_id,
    )
    doctor = slot.doctor
    date_str = request.GET.get("date") or request.POST.get("date")

    if not date_str:
        messages.error(request, "Date manquante.")
        return redirect("booking:doctor_slots", pk=doctor.pk)

    try:
        appointment_date = date.fromisoformat(date_str)
    except ValueError:
        messages.error(request, "Date invalide.")
        return redirect("booking:doctor_slots", pk=doctor.pk)

    if request.method == "POST":
        reason = request.POST.get("reason", "").strip()

        # Check if slot is still available
        already_booked = Appointment.objects.filter(
            doctor=doctor,
            date=appointment_date,
            time_slot=slot,
        ).exclude(status="cancelled").exists()

        if already_booked:
            messages.error(request, "Ce créneau vient d'être réservé. Veuillez en choisir un autre.")
            return redirect("booking:doctor_slots", pk=doctor.pk)

        appointment = Appointment.objects.create(
            patient=request.user,
            doctor=doctor,
            date=appointment_date,
            time_slot=slot,
            reason=reason,
            status="pending",
        )
        messages.success(request, "Rendez-vous confirmé avec succès !")
        return render(
            request,
            "booking/book_confirm.html",
            {
                "doctor": doctor,
                "slot": slot,
                "appointment_date": appointment_date,
                "appointment": appointment,
                "success": True,
            },
        )

    return render(
        request,
        "booking/book_confirm.html",
        {
            "doctor": doctor,
            "slot": slot,
            "appointment_date": appointment_date,
            "success": False,
        },
    )


@login_required
def my_appointments(request):
    """List user's appointments with status badges."""
    appointments = (
        Appointment.objects.filter(patient=request.user)
        .select_related("doctor__user", "doctor__clinic", "time_slot")
    )
    return render(request, "booking/my_appointments.html", {"appointments": appointments})


@login_required
def cancel_appointment(request, pk):
    """Cancel an appointment (set status to cancelled)."""
    appointment = get_object_or_404(Appointment, pk=pk, patient=request.user)

    if appointment.status not in ("pending", "confirmed"):
        messages.error(request, "Ce rendez-vous ne peut pas être annulé.")
    else:
        appointment.status = "cancelled"
        appointment.save(update_fields=["status", "updated_at"])
        messages.success(request, "Rendez-vous annulé.")

    return redirect("booking:my_appointments")
