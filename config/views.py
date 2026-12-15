from django.http import Http404, JsonResponse
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.shortcuts import render, redirect
from .demo_data import TASKS, CREATORS, CATEGORIES, CITIES
from .preview_forms import (
    ApplyForm, LoginForm, ProfileForm, RegisterForm, ServiceForm, TaskForm,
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


def dashboard(request):
    projects = ["Свет и силуэт", "Движение в кадре", "Линии и форма", "Свет и форма"]
    gallery = [dict(c, title=title) for c, title in zip(CREATORS, projects)]
    tasks = TASKS[:2] if request.session.get("preview_mode") == "customer" else TASKS
    return render(request, "dashboard.html", _ctx(
        creators=CREATORS, tasks=tasks, gallery=gallery, labels=["Предыдущие рекомендации", "Следующие рекомендации"], page_class="home-page",
    ))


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


def task_create(request):
    return _form_preview(request, "tasks/create.html", TaskForm)


def task_apply(request, pk):
    task = next((t for t in TASKS if t["id"] == pk), None)
    if task is None:
        raise Http404("Задание не найдено")
    return _form_preview(request, "tasks/apply.html", ApplyForm, form_kwargs={"task": task}, task=task)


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
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method != "POST":
        return redirect(f"{reverse('home')}?auth={action}")
    form = form_class(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    # Presentation only. Never use these values for access control.
    request.session["preview_nick"] = form.cleaned_data.get("nickname", "anna.morozova")
    request.session["preview_mode"] = form.cleaned_data.get("mode", "creator")
    target = request.POST.get("next", "")
    if not target.startswith("/") or not url_has_allowed_host_and_scheme(target, set()):
        target = reverse("profile" if action == "register" else "dashboard")
    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"redirect": target})
    return redirect(target)


def login_preview(request):
    return _preview_account(request, LoginForm, "login")


def register_preview(request):
    return _preview_account(request, RegisterForm, "register")


def profile(request):
    initial = {"display_name": request.user.get_full_name() or request.user.get_username()} if request.user.is_authenticated else {"display_name": request.session.get("preview_nick", "")}
    return _form_preview(request, "users/profile.html", ProfileForm, form_kwargs={"initial": initial})


def service_create(request):
    return _form_preview(request, "users/service_form.html", ServiceForm)


def mine(request):
    completed = request.GET.get("status") == "completed"
    return render(request, "orders/mine.html", _ctx(
        tasks=TASKS[2:3] if completed else TASKS[:2], completed=completed,
        organizer=request.session.get("preview_mode") == "customer",
    ))


def applications(request):
    return render(request, "orders/mine.html", _ctx(tasks=TASKS[:2], applications=True))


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


def messages(request):
    return render(request, "orders/messages.html", _ctx(tasks=TASKS[:2]))


def notifications(request):
    return render(request, "orders/notifications.html", _ctx())


def prototype(request):
    return render(request, "prototype.html")

