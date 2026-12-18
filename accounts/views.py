from urllib.parse import urlencode

from django.contrib.auth import login
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from .forms import LoginForm, RegistrationForm
from .models import User


def _destination(request, default):
    data = request.POST if request.method == "POST" else request.GET
    target = data.get("next", "")
    if target.startswith("/") and url_has_allowed_host_and_scheme(target, allowed_hosts=set()):
        return target
    return reverse(default)


def _open_dialog(request, action):
    query = {"auth": action}
    if request.GET.get("next"):
        query["next"] = _destination(request, "dashboard")
    return redirect(f"{reverse('home')}?{urlencode(query)}")


def _success(request, default="dashboard"):
    target = _destination(request, default)
    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"redirect": target})
    return redirect(target)


@require_http_methods(["GET", "HEAD", "POST"])
def sign_in(request):
    if request.user.is_authenticated:
        return _success(request)
    if request.method != "POST":
        return _open_dialog(request, "login")

    form = LoginForm(request, data=request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    login(request, form.get_user())
    return _success(request)


@require_http_methods(["GET", "HEAD", "POST"])
def register(request):
    if request.user.is_authenticated:
        return _success(request)
    if request.method != "POST":
        return _open_dialog(request, "register")

    form = RegistrationForm(request.POST)
    if form.is_valid():
        data = form.cleaned_data.copy()
        data["account_type"] = data.pop("mode")
        try:
            with transaction.atomic():
                user = User.objects.create_user(**data)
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
            login(request, user, backend="accounts.backends.NicknameBackend")
            return _success(request, "profile")
    return JsonResponse({"errors": form.errors}, status=400)
