from django.shortcuts import render

from catalog.views import public_creator_profiles
from tasks.views import published_tasks

from .demo_data import CATEGORIES, CITIES, TASKS


def _ctx(**extra):
    return {"preview": True, "categories": CATEGORIES, "cities": CITIES, **extra}


def home(request):
    return render(request, "home.html", {
        "creators": public_creator_profiles().order_by("-pk")[:4],
        "page_class": "landing-page",
    })


def dashboard(request):
    return render(request, "dashboard.html", {"creators": public_creator_profiles().order_by("-pk")[:3], "tasks": published_tasks()[:2], "page_class": "home-page"})


def room(request):
    return render(request, "orders/room.html", _ctx(task=TASKS[0]))


def messages(request):
    return render(request, "orders/messages.html", _ctx())


def prototype(request):
    return render(request, "prototype.html")
