from django import forms
from .models import Pharmacy, Medication, Stock

INPUT_CSS = (
    "w-full h-14 px-4 bg-surface-container-highest rounded-xl border-none "
    "focus:ring-2 focus:ring-primary focus:bg-surface-container-lowest "
    "transition-all font-body text-sm text-on-surface placeholder:text-outline/60"
)
SELECT_CSS = INPUT_CSS
CHECKBOX_CSS = "w-5 h-5 rounded-lg border-outline text-primary focus:ring-primary"


class PharmacyForm(forms.ModelForm):
    class Meta:
        model = Pharmacy
        fields = ["name", "address", "phone", "latitude", "longitude"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT_CSS
        self.fields["latitude"].widget = forms.HiddenInput()
        self.fields["longitude"].widget = forms.HiddenInput()
        self.fields["address"].widget.attrs["rows"] = 2
        self.fields["address"].widget.attrs["placeholder"] = "Adresse complète de la pharmacie"
        self.fields["name"].widget.attrs["placeholder"] = "Ex: Pharmacie du Centre"
        self.fields["phone"].widget.attrs["placeholder"] = "Ex: +225 07 00 00 00"


class MedicationForm(forms.ModelForm):
    class Meta:
        model = Medication
        fields = ["name", "generic_name", "category", "description", "requires_prescription"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == "requires_prescription":
                field.widget.attrs["class"] = CHECKBOX_CSS
            else:
                field.widget.attrs["class"] = INPUT_CSS
        self.fields["name"].widget.attrs["placeholder"] = "Ex: Doliprane 1000mg"
        self.fields["generic_name"].widget.attrs["placeholder"] = "Ex: Paracétamol"
        self.fields["category"].widget.attrs["placeholder"] = "Ex: Antalgique"
        self.fields["description"].widget.attrs["rows"] = 2
        self.fields["description"].widget.attrs["placeholder"] = "Description optionnelle"


class StockForm(forms.Form):
    medication = forms.ModelChoiceField(
        queryset=Medication.objects.all(),
        label="Médicament",
        widget=forms.Select(attrs={"class": SELECT_CSS}),
    )
    quantity = forms.IntegerField(
        min_value=0,
        label="Quantité",
        widget=forms.NumberInput(attrs={"class": INPUT_CSS, "placeholder": "0"}),
    )
    price = forms.DecimalField(
        min_value=0,
        max_digits=10,
        decimal_places=0,
        label="Prix (FCFA)",
        widget=forms.NumberInput(attrs={"class": INPUT_CSS, "placeholder": "0"}),
    )


class StockUpdateForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=0,
        label="Quantité",
        widget=forms.NumberInput(attrs={"class": INPUT_CSS}),
    )
    price = forms.DecimalField(
        min_value=0,
        max_digits=10,
        decimal_places=0,
        label="Prix (FCFA)",
        widget=forms.NumberInput(attrs={"class": INPUT_CSS}),
    )


class QuickStockAdjustForm(forms.Form):
    """For the +/- quick adjustment buttons via HTMX."""
    adjustment = forms.IntegerField()
