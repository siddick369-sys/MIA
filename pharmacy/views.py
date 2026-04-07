import math

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MedicationForm, PharmacyForm, StockForm, StockUpdateForm
from .models import Medication, Pharmacy, Stock


# ──────────────────────────────────────────────
# PUBLIC VIEWS (search, detail, nearby)
# ──────────────────────────────────────────────

def search_view(request):
    on_duty = Pharmacy.objects.filter(is_on_duty=True)
    return render(request, "pharmacy/search.html", {"on_duty_pharmacies": on_duty})


def search_results(request):
    query = request.GET.get("q", "").strip()
    medications = []
    if query:
        medications = (
            Medication.objects.filter(
                Q(name__icontains=query) | Q(generic_name__icontains=query)
            )
            .prefetch_related("stocks__pharmacy")
            .distinct()[:20]
        )
    return render(
        request,
        "pharmacy/_search_results.html",
        {"medications": medications, "query": query},
    )


def pharmacy_detail(request, pk):
    pharmacy = get_object_or_404(Pharmacy, pk=pk)
    stocks = Stock.objects.filter(pharmacy=pharmacy, quantity__gt=0).select_related("medication")
    return render(
        request,
        "pharmacy/pharmacy_detail.html",
        {"pharmacy": pharmacy, "stocks": stocks},
    )


def _haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def nearby_pharmacies(request):
    address = request.GET.get("address", "").strip()
    pharmacies_with_distance = []
    error = None
    searched = False

    if address:
        searched = True
        try:
            from geopy.geocoders import Nominatim

            geolocator = Nominatim(user_agent="mia-pharmacy")
            location = geolocator.geocode(address)
            if location:
                lat, lon = location.latitude, location.longitude
                pharmacies = Pharmacy.objects.filter(
                    latitude__isnull=False, longitude__isnull=False
                )
                for pharmacy in pharmacies:
                    dist = _haversine(lat, lon, pharmacy.latitude, pharmacy.longitude)
                    pharmacies_with_distance.append((pharmacy, round(dist, 2)))
                pharmacies_with_distance.sort(key=lambda x: x[1])
            else:
                error = "Adresse introuvable. Veuillez reformuler."
        except Exception:
            error = "Service de localisation indisponible. Veuillez réessayer."

    return render(
        request,
        "pharmacy/nearby.html",
        {
            "pharmacies_with_distance": pharmacies_with_distance,
            "address": address,
            "error": error,
            "searched": searched,
        },
    )


# ──────────────────────────────────────────────
# PHARMACIST DASHBOARD (stock management)
# ──────────────────────────────────────────────

@login_required
def my_pharmacy(request):
    """Dashboard principal du pharmacien - vue de son stock."""
    pharmacy = Pharmacy.objects.filter(owner=request.user).first()

    if not pharmacy:
        return redirect("pharmacy:create_pharmacy")

    query = request.GET.get("q", "").strip()
    filter_type = request.GET.get("filter", "all")

    stocks = Stock.objects.filter(pharmacy=pharmacy).select_related("medication")

    if query:
        stocks = stocks.filter(
            Q(medication__name__icontains=query)
            | Q(medication__generic_name__icontains=query)
        )

    if filter_type == "low":
        stocks = stocks.filter(quantity__gt=0, quantity__lte=10)
    elif filter_type == "out":
        stocks = stocks.filter(quantity=0)
    elif filter_type == "available":
        stocks = stocks.filter(quantity__gt=0)

    total_items = stocks.count()
    total_value = stocks.aggregate(val=Sum("price"))["val"] or 0
    low_stock = stocks.filter(quantity__gt=0, quantity__lte=10).count()
    out_of_stock = stocks.filter(quantity=0).count()

    # HTMX: return only the stock list partial
    if request.headers.get("HX-Request"):
        return render(
            request,
            "pharmacy/_stock_list.html",
            {"stocks": stocks, "pharmacy": pharmacy},
        )

    return render(
        request,
        "pharmacy/my_pharmacy.html",
        {
            "pharmacy": pharmacy,
            "stocks": stocks,
            "query": query,
            "filter": filter_type,
            "total_items": total_items,
            "total_value": total_value,
            "low_stock": low_stock,
            "out_of_stock": out_of_stock,
        },
    )


@login_required
def create_pharmacy(request):
    """Créer sa pharmacie (si le pharmacien n'en a pas encore)."""
    if Pharmacy.objects.filter(owner=request.user).exists():
        return redirect("pharmacy:my_pharmacy")

    if request.method == "POST":
        form = PharmacyForm(request.POST)
        if form.is_valid():
            pharmacy = form.save(commit=False)
            pharmacy.owner = request.user
            pharmacy.save()
            messages.success(request, "Pharmacie créée avec succès !")
            return redirect("pharmacy:my_pharmacy")
    else:
        form = PharmacyForm()

    return render(request, "pharmacy/create_pharmacy.html", {"form": form})


@login_required
def add_stock(request):
    """Ajouter un médicament au stock de la pharmacie."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)

    if request.method == "POST":
        form = StockForm(request.POST)
        if form.is_valid():
            medication = form.cleaned_data["medication"]
            quantity = form.cleaned_data["quantity"]
            price = form.cleaned_data["price"]

            stock, created = Stock.objects.update_or_create(
                pharmacy=pharmacy,
                medication=medication,
                defaults={"quantity": quantity, "price": price},
            )
            if created:
                messages.success(request, f"{medication.name} ajouté au stock !")
            else:
                messages.success(request, f"{medication.name} mis à jour !")
            return redirect("pharmacy:my_pharmacy")
    else:
        form = StockForm()

    return render(request, "pharmacy/add_stock.html", {"form": form, "pharmacy": pharmacy})


@login_required
def edit_stock(request, pk):
    """Modifier la quantité et le prix d'un article en stock."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)
    stock = get_object_or_404(Stock, pk=pk, pharmacy=pharmacy)

    if request.method == "POST":
        form = StockUpdateForm(request.POST)
        if form.is_valid():
            stock.quantity = form.cleaned_data["quantity"]
            stock.price = form.cleaned_data["price"]
            stock.save()
            messages.success(request, f"{stock.medication.name} mis à jour !")
            return redirect("pharmacy:my_pharmacy")
    else:
        form = StockUpdateForm(initial={"quantity": stock.quantity, "price": stock.price})

    return render(
        request,
        "pharmacy/edit_stock.html",
        {"form": form, "stock": stock, "pharmacy": pharmacy},
    )


@login_required
def delete_stock(request, pk):
    """Supprimer un article du stock."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)
    stock = get_object_or_404(Stock, pk=pk, pharmacy=pharmacy)

    if request.method == "POST":
        name = stock.medication.name
        stock.delete()
        messages.success(request, f"{name} retiré du stock.")

    return redirect("pharmacy:my_pharmacy")


@login_required
def quick_adjust(request, pk):
    """Ajustement rapide +1 / -1 via HTMX."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)
    stock = get_object_or_404(Stock, pk=pk, pharmacy=pharmacy)

    adjustment = int(request.POST.get("adjustment", 0))
    new_qty = max(0, stock.quantity + adjustment)
    stock.quantity = new_qty
    stock.save()

    return render(request, "pharmacy/_stock_row.html", {"item": stock, "pharmacy": pharmacy})


@login_required
def add_medication(request):
    """Créer un nouveau médicament dans la base."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)

    if request.method == "POST":
        form = MedicationForm(request.POST)
        if form.is_valid():
            medication = form.save()
            messages.success(request, f"{medication.name} créé ! Vous pouvez maintenant l'ajouter à votre stock.")
            return redirect("pharmacy:add_stock")
    else:
        form = MedicationForm()

    return render(request, "pharmacy/add_medication.html", {"form": form, "pharmacy": pharmacy})


@login_required
def toggle_duty(request):
    """Basculer le statut de garde via HTMX."""
    pharmacy = get_object_or_404(Pharmacy, owner=request.user)

    if request.method == "POST":
        pharmacy.is_on_duty = not pharmacy.is_on_duty
        pharmacy.save(update_fields=["is_on_duty"])

    return render(request, "pharmacy/_duty_badge.html", {"pharmacy": pharmacy})
