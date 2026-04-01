from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Pharmacy, Medication, Stock
import math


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
    stocks = Stock.objects.filter(pharmacy=pharmacy, quantity__gt=0).select_related(
        "medication"
    )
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
            error = "Service de localisation indisponible. Veuillez reessayer."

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
