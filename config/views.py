from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from catalog.views import public_creator_profiles
from tasks.views import published_tasks

from .demo_data import CATEGORIES, CITIES, TASKS
from .preview_forms import ApplyForm


def _ctx(**extra):
    return {"preview": True, "categories": CATEGORIES, "cities": CITIES, **extra}


def _form_preview(request, template_name, form_class, form_kwargs=None, **extra):
    """Render a bound form without claiming that a preview action was saved."""
    form = form_class(request.POST if request.method == "POST" else None, **(form_kwargs or {}))
    if request.method == "POST" and form.is_valid():
        form.add_error(None, "Форма проверена в демонстрационном режиме. Изменения не сохранены.")
    return render(request, template_name, _ctx(form=form, **extra))


def home(request):
    return render(request, "home.html", {
        "creators": public_creator_profiles().order_by("-pk")[:4],
        "page_class": "landing-page",
    })


def dashboard(request):
    return render(request, "dashboard.html", {"creators": public_creator_profiles().order_by("-pk")[:3], "tasks": published_tasks()[:2], "page_class": "home-page"})


@login_required(login_url="login")
def task_apply(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    positions = {"roles": [(task.category.name, task.count)]}
    return _form_preview(
        request, "tasks/apply.html", ApplyForm, form_kwargs={"task": positions}, task=task,
    )


def room(request):
    return render(request, "orders/room.html", _ctx(task=TASKS[0]))


def messages(request):
    return render(request, "orders/messages.html", _ctx())


def notifications(request):
    return render(request, "orders/notifications.html", _ctx())


def prototype(request):
    return render(request, "prototype.html")
