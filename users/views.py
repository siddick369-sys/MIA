from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LoginForm, ProfileForm, RegisterForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect("users:profile")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data["username"],
            password=form.cleaned_data["password"],
        )
        if user is not None:
            login(request, user)
            messages.success(request, "Connexion reussie.")
            next_url = request.GET.get("next", "users:profile")
            return redirect(next_url)
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, "users/login.html", {"form": form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("users:profile")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Inscription reussie. Bienvenue !")
        return redirect("users:profile")

    return render(request, "users/register.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez ete deconnecte.")
    return redirect("users:login")


@login_required
def profile_view(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profil mis a jour.")
        return redirect("users:profile")

    return render(request, "users/profile.html", {"form": form})
