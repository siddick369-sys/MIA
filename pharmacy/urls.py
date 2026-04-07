from django.urls import path
from . import views

app_name = "pharmacy"

urlpatterns = [
    # Public
    path("", views.search_view, name="search"),
    path("search-results/", views.search_results, name="search_results"),
    path("pharmacy/<uuid:pk>/", views.pharmacy_detail, name="pharmacy_detail"),
    path("nearby/", views.nearby_pharmacies, name="nearby"),
    # Pharmacist dashboard
    path("mon-stock/", views.my_pharmacy, name="my_pharmacy"),
    path("creer-pharmacie/", views.create_pharmacy, name="create_pharmacy"),
    path("stock/ajouter/", views.add_stock, name="add_stock"),
    path("stock/<uuid:pk>/modifier/", views.edit_stock, name="edit_stock"),
    path("stock/<uuid:pk>/supprimer/", views.delete_stock, name="delete_stock"),
    path("stock/<uuid:pk>/ajuster/", views.quick_adjust, name="quick_adjust"),
    path("medicament/ajouter/", views.add_medication, name="add_medication"),
    path("garde/toggle/", views.toggle_duty, name="toggle_duty"),
]
