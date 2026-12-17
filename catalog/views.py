from functools import wraps
from django.templatetags.static import static

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Min, Q, Value
from django.db.models.functions import Concat
from django.shortcuts import get_object_or_404, redirect, render

from django.db import IntegrityError, transaction
from django.http import Http404
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from accounts.models import User

from django.forms.models import model_to_dict

from .forms import ProfileForm, ServiceForm, WorkForm
from .models import CreatorCategory, CreatorProfile, PortfolioPhoto, PortfolioWork, Service, remove_photo_after_commit


def public_creator_profiles():
    return CreatorProfile.objects.select_related("user").prefetch_related("specialties").filter(
        user__is_active=True,
        specialties__isnull=False,
    ).annotate(rating=Avg("user__reviews__rating")).distinct()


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
        profiles = profiles.filter(specialties__name=category)
    if city:
        profiles = profiles.filter(city=city)

    return render(request, "creators/list.html", {
        "creators": [creator_card(p) for p in profiles.annotate(
            starting_rate=Min("services__min_hourly_rate", filter=Q(services__is_active=True)),
        ).order_by("user__nickname", "pk")],
        "categories": CreatorCategory.objects.values_list("name", flat=True),
        "cities": public_profiles.exclude(city="").order_by("city").values_list("city", flat=True).distinct(),
        "query": query,
        "selected_category": category,
        "selected_city": city,
    })


@require_safe
def creator_detail(request, pk):
    creator = get_object_or_404(public_creator_profiles(), pk=pk)
    card = creator_card(creator)
    card["reviews"] = creator.user.reviews.select_related("author")
    card["works"] = creator.works.prefetch_related("photos")
    card["services"] = [(s.title, f"{price(s)} ₽") for s in creator.services.filter(is_active=True)]
    return render(request, "creators/detail.html", {"creator": card})


def price(service):
    low, high = service.min_hourly_rate, service.max_hourly_rate
    return low if low == high else f"{low}–{high}"


def creator_card(profile):
    rate = getattr(profile, "starting_rate", None)
    return {
        "id": profile.pk, "name": profile.user.get_full_name() or profile.user.nickname,
        "nick": f"@{profile.user.nickname}", "category": ", ".join(c.name for c in profile.specialties.all()),
        "city": profile.city, "bio": profile.description,
        "image": profile.avatar.url if profile.avatar else static("img/asset-36.png"),
        "rating": round(profile.rating, 1) if profile.rating else None,
        "price": f"от {rate} ₽" if rate is not None else "",
    }


def creator_only(view):
    @wraps(view)
    @login_required(login_url="login")
    def wrapper(request, *args, **kwargs):
        if request.user.account_type != User.AccountType.CREATOR:
            return redirect("profile")
        return view(request, *args, **kwargs)
    return wrapper


def projects():
    return PortfolioWork.objects.filter(profile__user__is_active=True).select_related(
        "profile__user",
    ).prefetch_related("photos")


@login_required(login_url="login")
def gallery(request):
    return render(request, "gallery.html", {"gallery": projects()})


@login_required(login_url="login")
def work_detail(request, pk):
    return render(request, "work.html", {"project": get_object_or_404(projects(), pk=pk)})


def portfolio(request):
    return projects().filter(profile__user=request.user)


@creator_only
@require_POST
def work_delete(request, pk):
    get_object_or_404(portfolio(request), pk=pk).delete()
    messages.success(request, "Работа удалена из портфолио.")
    return redirect("profile")


@creator_only
def my_work(request, pk):
    return render(request, "work.html", {"work": get_object_or_404(portfolio(request), pk=pk), "pk": pk})


@creator_only
def work_edit(request, pk=None):
    work = get_object_or_404(portfolio(request), pk=pk) if pk else None
    initial = model_to_dict(work) if work else {}
    initial["photo_count"] = work.photos.count() if work else 0
    if work:
        initial["team"] = ", ".join(work.team.values_list("nickname", flat=True))
    form = WorkForm(request.POST if request.method == "POST" else None, request.FILES or None, initial=initial)
    if form.is_valid():
        with transaction.atomic():
            profile, _ = CreatorProfile.objects.select_for_update().get_or_create(user=request.user)
            data = form.cleaned_data.copy()
            images = data.pop("photos")
            team = data.pop("team")
            data.pop("permission")
            if work:
                work = get_object_or_404(PortfolioWork.objects.select_for_update(), profile=profile, pk=pk)
            else:
                work = PortfolioWork(profile=profile)
            offset = work.photos.count() if work.pk else 0
            if offset + len(images) + bool(data["cover"]) > 4:
                form.add_error("photos", "В работе может быть до 4 фотографий.")
            else:
                previous = work.cover
                for key, value in data.items():
                    setattr(work, key, value)
                work.save()
                work.team.set(member for member in team if member.pk != request.user.pk)
                if previous != work.cover:
                    remove_photo_after_commit(previous)
                for index, image in enumerate(images, start=offset):
                    PortfolioPhoto.objects.create(work=work, position=index, image=image)
                return redirect("my_work", pk=work.pk)
    return render(request, "work.html", {"form": form, "pk": pk})


def profile_data(request):
    user = request.user
    profile = CreatorProfile.objects.filter(user=user).first() or CreatorProfile(user=user)
    return {
        "nick": user.nickname, "first_name": user.first_name, "last_name": user.last_name,
        "mode": user.account_type, "company": profile.company, "city": profile.city,
        "specialties": list(profile.specialties.values_list("name", flat=True)) if profile.pk else [],
        "creator_bio": profile.description, "customer_bio": profile.customer_bio,
        "bio": profile.description if user.account_type == "creator" else profile.customer_bio,
        "avatar": profile.avatar,
    }


@login_required(login_url="login")
@require_safe
def profile(request):
    offers = Service.objects.filter(profile__user=request.user)
    return render(request, "users/profile.html", {
        "reviews": request.user.reviews.select_related("author"),
        "rating": request.user.reviews.aggregate(score=Avg("rating"))["score"],
        "person": profile_data(request), "works": portfolio(request),
        "services": [{"id": s.pk, "title": s.title, "description": s.description,
                      "price": price(s)} for s in offers],
    })


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def profile_edit(request):
    user = request.user
    person = profile_data(request)
    form = ProfileForm(request.POST if request.method == "POST" else None, request.FILES or None, initial=person)
    if form.is_valid():
        data = form.cleaned_data
        if data.pop("remove_avatar"):
            data["avatar"] = ""
        categories = data.get("specialties", [])
        if User.objects.exclude(pk=user.pk).filter(nickname=data["nick"]).exists():
            form.add_error("nick", "Этот никнейм уже занят.")
        else:
            try:
                with transaction.atomic():
                    user.nickname = data["nick"]
                    user.first_name = data["first_name"]
                    user.last_name = data["last_name"]
                    user.account_type = data["mode"]
                    user.save(update_fields=["nickname", "first_name", "last_name", "account_type"])
                    profile, _ = CreatorProfile.objects.update_or_create(user=user, defaults={
                        "city": data["city"], "description": data["creator_bio"],
                        "customer_bio": data["customer_bio"], "company": data["company"],
                        "avatar": data["avatar"] or "",
                    })
                    if person["avatar"] != profile.avatar:
                        remove_photo_after_commit(person["avatar"])
                    profile.specialties.set(CreatorCategory.objects.filter(name__in=categories))
            except IntegrityError:
                user.refresh_from_db()
                form.add_error(None, "Не удалось сохранить профиль. Проверьте никнейм.")
            else:
                return redirect("profile")
    return render(request, "users/profile_edit.html", {"form": form, "person": person})


@creator_only
@require_http_methods(["GET", "HEAD", "POST"])
def service_form(request, pk=None):
    creator = CreatorProfile.objects.filter(user=request.user).first()
    if not creator:
        messages.info(request, "Сначала заполните профиль креатора.")
        return redirect("profile_edit")
    service = get_object_or_404(Service, pk=pk, profile=creator) if pk else Service(profile=creator)
    initial = {"title": service.title, "description": service.description, "price": service.min_hourly_rate}
    form = ServiceForm(request.POST if request.method == "POST" else None, initial=initial)
    if form.is_valid():
        service.title = form.cleaned_data["title"]
        service.description = form.cleaned_data["description"]
        if not pk or "price" in form.changed_data:
            service.min_hourly_rate = service.max_hourly_rate = form.cleaned_data["price"]
        service.save()
        return redirect(reverse("profile") + "#services")
    return render(request, "users/service_form.html", {"form": form, "editing": bool(pk)})
