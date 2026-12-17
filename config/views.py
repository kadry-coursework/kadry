from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from catalog.views import creator_card, projects, public_creator_profiles
from tasks.views import published_tasks, task_card


def account_context(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "account_mode": request.user.account_type,
        "mode_label": "Режим креатора" if request.user.account_type == "creator" else "Режим заказчика",
    }


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "home.html", {
        "creators": public_creator_profiles().order_by("-pk")[:4],
        "page_class": "landing-page",
    })


@login_required(login_url="login")
def dashboard(request):
    customer = request.user.account_type == "customer"
    creators = public_creator_profiles().exclude(user=request.user)
    tasks = published_tasks().filter(status="active").exclude(author=request.user).exclude(
        positions__applications__creator__user=request.user,
    )
    if not customer and hasattr(request.user, "creator_profile"):
        specialties = request.user.creator_profile.specialties.all()
        if specialties.exists():
            tasks = tasks.filter(positions__category__in=specialties).distinct()
    return render(request, "dashboard.html", {
        "creators": [creator_card(p) for p in creators[:8]],
        "tasks": [task_card(t) for t in tasks[:2 if customer else 8]],
        "gallery": projects(),
        "labels": ["Предыдущие рекомендации", "Следующие рекомендации"],
        "page_class": "home-page",
    })


def prototype(request):
    return render(request, "prototype.html")
