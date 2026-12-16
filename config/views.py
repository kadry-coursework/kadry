from functools import wraps
from urllib.parse import urlencode

from django.contrib import messages as alerts
from django.templatetags.static import static
from django.views.decorators.http import require_POST
from django.http import Http404, JsonResponse
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.shortcuts import render, redirect
from .demo_data import TASKS, CREATORS, CATEGORIES, CITIES, SAMPLE_PROFILES, SAMPLE_WORKS, SAMPLE_SERVICES
from .preview_forms import (
    MODES, WorkForm, ApplyForm, LoginForm, ProfileForm, RegisterForm, ServiceForm, TaskForm,
)


def _ctx(**extra):
    return {"preview": True, "categories": CATEGORIES, "cities": CITIES, **extra}


def _form_preview(request, template_name, form_class, form_kwargs=None, **extra):
    """Render a bound form without claiming that a preview action was saved."""
    form = form_class(request.POST if request.method == "POST" else None, **(form_kwargs or {}))
    if request.method == "POST" and form.is_valid():
        form.add_error(None, "Форма проверена в демонстрационном режиме. Изменения не сохранены.")
    return render(request, template_name, _ctx(form=form, **extra))


def home(request):
    if request.user.is_authenticated or request.session.get("preview_nick"):
        return redirect("dashboard")
    people = {c["id"]: c for c in CREATORS}
    cards = [
        dict(people[pk], cover=f"asset-{number}.jpeg", caption=people[pk]["bio"].split(".")[0] + ".")
        for pk, number in ((4, 14), (2, 20), (1, 18), (5, 25)) if pk in people
    ]
    return render(request, "home.html", _ctx(creators=cards, page_class="landing-page"))


def account_context(request):
    signed_in = request.user.is_authenticated or bool(request.session.get("preview_nick"))
    mode = request.session.get("preview_mode", "creator") if signed_in else None
    return {"account_mode": mode, "mode_label": dict(MODES).get(mode)}


def private(mode=None):
    """Route preview screens by the selected mode. No real account permissions."""
    def decorate(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            current = account_context(request)["account_mode"]
            if not current:
                query = urlencode({"auth": "login", "mode": mode or "creator", "next": request.get_full_path()})
                return redirect(f"{reverse('home')}?{query}")
            if mode and mode != current:
                alerts.info(request, f"Для этого действия выберите «{dict(MODES)[mode]}» в профиле.")
                return redirect("profile")
            return view(request, *args, **kwargs)
        return wrapper
    return decorate


@private()
@require_POST
def switch_mode(request):
    mode = request.POST.get("mode")
    if mode not in dict(MODES):
        return JsonResponse({"error": "Неизвестный режим"}, status=400)
    request.session["preview_mode"] = mode
    return redirect("dashboard")


def projects():
    titles = ["Свет и силуэт", "Движение в кадре", "Линии и форма", "Свет и форма"]
    return [dict(c, title=title) for c, title in zip(CREATORS, titles)]


@private()
def dashboard(request):
    customer = account_context(request)["account_mode"] == "customer"
    return render(request, "dashboard.html", _ctx(
        creators=CREATORS if customer else [], tasks=[] if customer else TASKS,
        gallery=projects(), labels=["Предыдущие рекомендации", "Следующие рекомендации"], page_class="home-page",
    ))


@private()
def gallery(request):
    return render(request, "gallery.html", {"gallery": projects()})


@private()
def work_detail(request, pk):
    project = next((p for p in projects() if p["id"] == pk), None)
    if not project:
        raise Http404
    return render(request, "work.html", {"project": project})


def demo_profile(request):
    return request.session.get("sample_profile", request.session.get("preview_nick") == "anna.morozova")


def portfolio(request):
    works = request.session.get("portfolio")
    if works is None:
        works = [dict(title=title, genre=genre, cover=static("img/" + image))
                 for title, genre, image in SAMPLE_WORKS] if demo_profile(request) else []
    # Older sessions used the position in the list as the work ID.
    return [dict(work, id=work.get("id", index)) for index, work in enumerate(works, 1)]


def portfolio_item(request, pk):
    for work in portfolio(request):
        if work["id"] == pk:
            return work
    raise Http404


@private("creator")
@require_POST
def work_delete(request, pk):
    works = portfolio(request)
    remaining = [work for work in works if work["id"] != pk]
    if len(remaining) == len(works):
        raise Http404
    request.session["portfolio"] = remaining
    request.session.setdefault("next_work_id", max(work["id"] for work in works) + 1)
    alerts.success(request, "Работа удалена из портфолио.")
    return redirect("profile")


@private("creator")
def my_work(request, pk):
    return render(request, "work.html", {"work": portfolio_item(request, pk), "pk": pk})


@private("creator")
def work_edit(request, pk=None):
    initial = portfolio_item(request, pk) if pk is not None else {}
    form = WorkForm(request.POST if request.method == "POST" else None, request.FILES or None, initial=initial)
    if form.is_valid():
        works = portfolio(request)
        if pk is None:
            pk = request.session.get("next_work_id", len(works) + 1)
            request.session["next_work_id"] = pk + 1
            works.append(dict(form.cleaned_data, id=pk))
        else:
            works[works.index(initial)] = dict(form.cleaned_data, id=pk)
        request.session["portfolio"] = works
        return redirect("my_work", pk=pk)
    return render(request, "work.html", {"form": form, "pk": pk})


def tasks(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    city = request.GET.get("city", "")
    items = [t for t in TASKS if (not query or query.casefold() in (t["title"] + " " + t["description"]).casefold())
             and (not category or any(r[0] == category for r in t["roles"]))
             and (not city or t["city"] == city)]
    return render(request, "tasks/list.html", _ctx(tasks=items, query=query, selected_category=category, selected_city=city))


def task_detail(request, pk):
    task = next((t for t in TASKS if t["id"] == pk), None)
    if task is None:
        raise Http404("Задание не найдено")
    return render(request, "tasks/detail.html", _ctx(task=task))


@private("customer")
def task_create(request):
    form = TaskForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        data = form.cleaned_data
        drafts = request.session.get("task_drafts", [])
        drafts.append({**data, "date": data["date"].isoformat(), "budget": str(data["budget"])})
        request.session["task_drafts"] = drafts
        return redirect("mine")
    return render(request, "tasks/create.html", _ctx(form=form))


@private("creator")
def task_apply(request, pk):
    task = next((t for t in TASKS if t["id"] == pk), None)
    if task is None:
        raise Http404("Задание не найдено")
    replies = request.session.get("replies", {})
    form = ApplyForm(request.POST if request.method == "POST" else None, task=task, initial=replies.get(str(pk)))
    if form.is_valid():
        replies[str(pk)] = {**form.cleaned_data, "amount": str(form.cleaned_data["amount"])}
        request.session["replies"] = replies
        return redirect("applications")
    return render(request, "tasks/apply.html", _ctx(form=form, task=task))


def creators(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    city = request.GET.get("city", "")
    items = [c for c in CREATORS if (not query or query.casefold() in (c["name"] + " " + c["nick"]).casefold())
             and (not category or c["category"] == category)
             and (not city or c["city"] == city)]
    return render(request, "creators/list.html", _ctx(creators=items, query=query, selected_category=category, selected_city=city))


def creator_detail(request, pk):
    creator = next((c for c in CREATORS if c["id"] == pk), None)
    if creator is None:
        raise Http404("Креатор не найден")
    return render(request, "creators/detail.html", _ctx(creator=creator))


def _preview_account(request, form_class, action):
    if account_context(request)["account_mode"]:
        return redirect("dashboard")
    if request.method != "POST":
        return redirect(f"{reverse('home')}?auth={action}")
    form = form_class(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    # Presentation only. Never use these values for access control.
    request.session["sample_profile"] = action == "login"
    request.session["preview_nick"] = form.cleaned_data.get("nickname", "anna.morozova")
    request.session["preview_mode"] = form.cleaned_data.get("mode") or "creator"
    target = request.POST.get("next", "")
    if action == "register" or not target.startswith("/") or not url_has_allowed_host_and_scheme(target, set()):
        target = reverse("profile" if action == "register" else "dashboard")
    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"redirect": target})
    return redirect(target)


def login_preview(request):
    return _preview_account(request, LoginForm, "login")


def register_preview(request):
    return _preview_account(request, RegisterForm, "register")


def profile_data(request):
    mode = account_context(request)["account_mode"]
    sample = demo_profile(request)
    data = dict(request.session.get(f"profile_{mode}", SAMPLE_PROFILES[mode] if sample else {}))
    data["nick"] = request.session.get("profile_nick") or request.user.get_username() or request.session.get("preview_nick")
    if "display_name" in data:
        data["first_name"] = data["display_name"]
    if data.get("category"):
        data["specialties"] = [data["category"]]
    if sample:
        data.setdefault("avatar", static("img/asset-21.jpeg"))
    return data


def services(request):
    return request.session.get("services", SAMPLE_SERVICES if demo_profile(request) else [])


@private()
def profile(request):
    if request.method == "POST":
        return profile_edit(request)
    return render(request, "users/profile.html", {
        "person": profile_data(request), "sample": demo_profile(request),
        "works": portfolio(request), "services": services(request),
    })


@private()
def profile_edit(request):
    mode = account_context(request)["account_mode"]
    person = profile_data(request)
    form = ProfileForm(request.POST if request.method == "POST" else None, request.FILES or None, initial=person)
    form.fields.pop("specialties" if mode == "customer" else "company")
    if form.is_valid():
        data = form.cleaned_data
        if data.pop("remove_avatar"):
            data["avatar"] = ""
        nick = data.pop("nick")
        request.session["profile_nick"] = nick
        if not request.user.is_authenticated:
            request.session["preview_nick"] = nick
        request.session[f"profile_{mode}"] = data
        alerts.success(request, "Профиль сохранён до выхода из демоаккаунта.")
        return redirect("profile")
    return render(request, "users/profile_edit.html", {"form": form, "person": person})


@private("creator")
def service_create(request, pk=None):
    offers = list(services(request))
    if pk is not None and not 1 <= pk <= len(offers):
        raise Http404
    form = ServiceForm(request.POST if request.method == "POST" else None,
                       initial=offers[pk - 1] if pk else {})
    if form.is_valid():
        offer = dict(form.cleaned_data, price=str(form.cleaned_data["price"]))
        if pk:
            offers[pk - 1] = offer
        else:
            offers.append(offer)
        request.session["services"] = offers
        return redirect(reverse("profile") + "#services")
    return render(request, "users/service_form.html", {"form": form, "editing": bool(pk)})


@private()
def mine(request):
    completed = request.GET.get("status") == "completed"
    return render(request, "orders/mine.html", _ctx(
        tasks=TASKS[2:3] if completed else TASKS[:2], completed=completed,
        drafts=request.session.get("task_drafts", []),
        organizer=request.session.get("preview_mode") == "customer",
    ))


@private("creator")
def applications(request):
    replies = request.session.get("replies", {})
    items = [dict(t, reply=replies[str(t["id"])]) for t in TASKS if str(t["id"]) in replies]
    return render(request, "orders/mine.html", _ctx(tasks=items, applications=True))


@private()
def room(request):
    pk = request.GET.get("task", str(TASKS[0]["id"]))
    task = next((t for t in TASKS if str(t["id"]) == pk), None)
    if task is None:
        raise Http404("Задание не найдено")

    organizer = request.session.get("preview_mode") == "customer"
    team = [{"key": "owner", "name": "Вы" if organizer else task["author"],
             "role": "Организатор", "self": organizer}]
    for index, (role, *_) in enumerate(task["roles"]):
        if not organizer and index == 0:
            team.append({"key": "self", "name": "Вы", "role": role, "self": True})
            continue
        creator = next((c for c in CREATORS if c["category"] == role), None)
        if creator:
            team.append({"key": f"c{creator['id']}", "name": creator["name"],
                         "role": role, "creator_id": creator["id"], "image": creator["image"]})

    channels = [member for member in team if not member.get("self")]
    if len(team) > 2:
        channels.insert(0, {"key": "group", "name": "Общий чат", "role": "Вся команда",
                            "sender": channels[0]["name"] if organizer else "Организатор"})
    for member in team + channels:
        member["initials"] = "".join(word[0] for word in member["name"].lstrip("@").split()[:2]).upper()

    return render(request, "orders/room.html", _ctx(
        task=task, team=team, channels=channels, organizer=organizer,
        chat_user=request.user.get_username() or request.session.get("preview_nick", "guest"),
    ))


@private()
def messages(request):
    return render(request, "orders/messages.html", _ctx(tasks=TASKS[:2]))


@private()
def notifications(request):
    return render(request, "orders/notifications.html", _ctx())


def prototype(request):
    return render(request, "prototype.html")

