from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import RegistrationForm
from .models import User


@require_http_methods(["GET", "HEAD", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                User.objects.create_user(**form.cleaned_data)
        except IntegrityError:
            email = form.cleaned_data["email"]
            nickname = form.cleaned_data["nickname"]
            if User.objects.filter(email__iexact=email).exists():
                form.add_error("email", "Этот email уже используется.")
            if User.objects.filter(nickname=nickname).exists():
                form.add_error("nickname", "Этот никнейм уже занят.")
            if not form.errors:
                raise
        else:
            messages.success(request, "Аккаунт создан. Войди по никнейму и паролю.")
            return redirect("login")

    return render(request, "users/register.html", {"form": form})
