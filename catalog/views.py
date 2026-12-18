from functools import wraps
from django.templatetags.static import static

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Min, Q, Value
from django.db.models.functions import Concat
from django.shortcuts import get_object_or_404, redirect, render

from django.db import IntegrityError, transaction
from django.http import Http404, JsonResponse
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
    return f"{low:.0f}" if low == high else f"{low:.0f}–{high:.0f}"


def creator_card(profile):
    rate = getattr(profile, "starting_rate", None)
    return {
        "id": profile.pk, "name": profile.user.get_full_name() or profile.user.nickname,
        "nick": f"@{profile.user.nickname}", "category": ", ".join(c.name for c in profile.specialties.all()),
        "city": profile.city, "bio": profile.description,
        "image": profile.avatar.url if profile.avatar else static("img/asset-36.png"),
        "rating": round(profile.rating, 1) if profile.rating else None,
        "price": f"от {rate:.0f} ₽" if rate is not None else "",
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


def other_projects(user):
    return projects().exclude(profile__user=user)


@login_required(login_url="login")
def gallery(request):
    return render(request, "gallery.html", {"gallery": other_projects(request.user)})


@login_required(login_url="login")
def work_detail(request, pk):
    work = get_object_or_404(projects(), pk=pk)
    return render(request, "work.html", {"project": work, "team_members": work_team(work)})


def work_team(work):
    return work.team.filter(is_active=True, is_blocked=False).select_related(
        "creator_profile",
    ).prefetch_related("creator_profile__specialties").order_by("nickname")


@login_required(login_url="login")
@require_safe
def work_member_profile(request, pk, user_id):
    work = get_object_or_404(projects(), pk=pk)
    if user_id == work.profile.user_id:
        person = work.profile.user
        profile = work.profile
    else:
        person = get_object_or_404(work_team(work), pk=user_id)
        profile = getattr(person, "creator_profile", None)
    if not person.is_active or person.is_blocked:
        raise Http404
    if person.pk == request.user.pk:
        return redirect("profile")
    if profile and profile.specialties.exists():
        return redirect("creator_detail", pk=profile.pk)
    card = {
        "name": person.get_full_name() or person.nickname,
        "nick": f"@{person.nickname}",
        "image": profile.avatar.url if profile and profile.avatar else static("img/asset-36.png"),
    }
    return render(request, "creators/detail.html", {"creator": card, "team_work": work})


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
    work = get_object_or_404(portfolio(request), pk=pk)
    return render(request, "work.html", {"work": work, "pk": pk, "team_members": work_team(work)})


@creator_only
@require_safe
def team_search(request):
    query = request.GET.get("q", "").strip().lstrip("@")
    if not query or len(query) > 80:
        return JsonResponse([], safe=False)
    names = User.objects.filter(is_active=True, is_blocked=False, nickname__istartswith=query).exclude(
        pk=request.user.pk,
    ).order_by("nickname").values_list("nickname", flat=True)[:10]
    return JsonResponse(list(names), safe=False)


@creator_only
@require_http_methods(["GET", "HEAD", "POST"])
@transaction.atomic
def work_edit(request, pk=None):
    submitting = request.method == "POST"
    works = portfolio(request)
    if submitting and pk:
        works = works.select_for_update(of=("self",))
    work = get_object_or_404(works, pk=pk) if pk else None
    initial = model_to_dict(work, exclude=["cover"]) if work else {}
    if work:
        initial["team"] = ", ".join(work.team.values_list("nickname", flat=True))
    active_roles = list(CreatorCategory.objects.filter(
        specialists__user=request.user,
    ).values_list("name", flat=True))
    form = WorkForm(
        request.POST if submitting else None, request.FILES if submitting else None,
        initial=initial, work=work, active_roles=active_roles,
    )
    if form.is_valid():
        if work is None:
            profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
            work = PortfolioWork(profile=profile)
        data = form.cleaned_data
        for field in ("title", "genre", "year", "about", "role", "contribution"):
            setattr(work, field, data[field])
        if data["cover"] or data["remove_cover"]:
            remove_photo_after_commit(work.cover)
            work.cover = data["cover"] or ""
        work.save()
        work.team.set(member for member in data["team"] if member.pk != request.user.pk)
        for photo, replacement, removal in form.photo_controls:
            if data[removal.name]:
                photo.delete()
            elif data[replacement.name]:
                remove_photo_after_commit(photo.image)
                photo.image = data[replacement.name]
                photo.save(update_fields=["image"])
        position = max((photo.position for photo in form.saved_photos), default=-1) + 1
        for offset, image in enumerate(data["photos"], start=position):
            PortfolioPhoto.objects.create(work=work, position=offset, image=image)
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
    return render_profile(request)


def render_profile(request, edited_service=None, edit_form=None):
    offers = Service.objects.filter(profile__user=request.user)
    return render(request, "users/profile.html", {
        "reviews": request.user.reviews.select_related("author"),
        "rating": request.user.reviews.aggregate(score=Avg("rating"))["score"],
        "person": profile_data(request), "works": portfolio(request),
        "services": [{
            "id": service.pk,
            "title": service.title,
            "description": service.description,
            "price": price(service),
            "form": edit_form if service.pk == edited_service else service_fields(service),
            "reopen": service.pk == edited_service,
        } for service in offers] if request.user.account_type == User.AccountType.CREATOR else [],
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
    form = service_fields(service, request.POST if request.method == "POST" else None)
    if form.is_valid():
        service.title = form.cleaned_data["title"]
        service.description = form.cleaned_data["description"]
        if not pk or "price" in form.changed_data:
            service.min_hourly_rate = service.max_hourly_rate = form.cleaned_data["price"]
        service.save()
        return redirect(reverse("profile") + "#services")
    if pk and request.POST.get("in_profile") == "1":
        return render_profile(request, edited_service=service.pk, edit_form=form)
    return render(request, "users/service_form.html", {"form": form, "editing": bool(pk)})


def service_fields(service, data=None):
    return ServiceForm(data, auto_id=f"id_service_{service.pk or 'new'}_%s", initial={
        "title": service.title,
        "description": service.description,
        "price": round(service.min_hourly_rate) if service.min_hourly_rate is not None else None,
    })
