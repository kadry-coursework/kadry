from django.http import Http404
from django.shortcuts import render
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
    return render(request, "home.html", _ctx(creators=CREATORS[:4], page_class="landing-page"))


def dashboard(request):
    return render(request, "dashboard.html", _ctx(creators=CREATORS[:3], tasks=TASKS[:2], page_class="home-page"))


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


def login_preview(request):
    return _form_preview(request, "users/login.html", LoginForm)


def register_preview(request):
    return _form_preview(request, "users/register.html", RegisterForm)


def profile(request):
    initial = {"display_name": request.user.get_full_name() or request.user.get_username()} if request.user.is_authenticated else {}
    return _form_preview(request, "users/profile.html", ProfileForm, form_kwargs={"initial": initial})


def service_create(request):
    return _form_preview(request, "users/service_form.html", ServiceForm)


def mine(request):
    return render(request, "orders/mine.html", _ctx(tasks=TASKS[:2]))


def room(request):
    return render(request, "orders/room.html", _ctx(task=TASKS[0]))


def messages(request):
    return render(request, "orders/messages.html", _ctx())


def notifications(request):
    return render(request, "orders/notifications.html", _ctx())


def prototype(request):
    return render(request, "prototype.html")

