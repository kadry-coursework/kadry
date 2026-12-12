from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Min, Q, Value
from django.db.models.functions import Concat
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from accounts.models import User
from wallets.services import balance_for

from .forms import CreatorProfileForm, ServiceForm
from .models import CreatorCategory, CreatorProfile, Service


def public_creator_profiles():
    return CreatorProfile.objects.select_related("category", "user").filter(
        user__is_active=True,
        user__account_type=User.AccountType.CREATOR,
    )


@require_safe
def creators(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    city = request.GET.get("city", "")

    public_profiles = public_creator_profiles()
    profiles = public_profiles
    if query:
        profiles = profiles.alias(
            full_name=Concat("user__first_name", Value(" "), "user__last_name"),
        ).filter(Q(user__nickname__icontains=query) | Q(full_name__icontains=query))
    if category:
        profiles = profiles.filter(category__code=category)
    if city:
        profiles = profiles.filter(city=city)

    return render(request, "creators/list.html", {
        "creators": profiles.annotate(
            starting_rate=Min("services__min_hourly_rate", filter=Q(services__is_active=True)),
        ).order_by("user__nickname", "pk"),
        "categories": CreatorCategory.objects.all(),
        "cities": public_profiles.exclude(city="").order_by("city").values_list("city", flat=True).distinct(),
        "query": query,
        "selected_category": category,
        "selected_city": city,
    })


@require_safe
def creator_detail(request, pk):
    creator = get_object_or_404(public_creator_profiles(), pk=pk)
    return render(request, "creators/detail.html", {
        "creator": creator,
        "services": creator.services.filter(is_active=True),
    })


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def profile(request):
    if request.user.account_type != User.AccountType.CREATOR:
        if request.method == "POST":
            raise PermissionDenied
        return render(request, "users/profile.html", {"balance": balance_for(request.user)})

    creator = CreatorProfile.objects.filter(user=request.user).first()
    form = CreatorProfileForm(
        request.POST if request.method == "POST" else None,
        instance=creator,
    )
    if request.method == "POST" and form.is_valid():
        CreatorProfile.objects.update_or_create(user=request.user, defaults=form.cleaned_data)
        messages.success(request, "Профиль сохранён.")
        return redirect("profile")

    return render(request, "users/profile.html", {
        "form": form,
        "creator": creator,
        "balance": balance_for(request.user),
        "services": creator.services.all() if creator else (),
    })


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def service_form(request, pk=None):
    if request.user.account_type != User.AccountType.CREATOR:
        raise PermissionDenied

    service = None
    if pk is not None:
        service = get_object_or_404(Service, pk=pk, profile__user=request.user)
        creator = service.profile
    else:
        creator = CreatorProfile.objects.filter(user=request.user).first()
        if creator is None:
            messages.info(request, "Сначала заполните профиль креатора.")
            return redirect("profile")

    form = ServiceForm(request.POST if request.method == "POST" else None, instance=service)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        changed_fields = set(form.changed_data)
        rate_fields = {"min_hourly_rate", "max_hourly_rate"}
        if changed_fields & rate_fields:
            changed_fields.update(rate_fields)

        if service is None:
            entry.profile = creator
            entry.save()
        else:
            entry.save(update_fields=changed_fields)
        messages.success(request, "Услуга сохранена.")
        return redirect("profile")

    return render(request, "users/service_form.html", {"form": form, "service": service})
