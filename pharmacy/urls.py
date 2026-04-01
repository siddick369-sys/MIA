from django.urls import path
from . import views

app_name = "pharmacy"

urlpatterns = [
    path("", views.search_view, name="search"),
    path("search-results/", views.search_results, name="search_results"),
    path("pharmacy/<uuid:pk>/", views.pharmacy_detail, name="pharmacy_detail"),
    path("nearby/", views.nearby_pharmacies, name="nearby"),
]
