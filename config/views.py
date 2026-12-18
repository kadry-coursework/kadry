from random import shuffle

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from catalog.views import creator_card, other_projects, public_creator_profiles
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
    recommendations = [
        ("task", task_card(task)) for task in tasks[:2 if customer else 8]
    ] + [
        ("creator", creator_card(creator)) for creator in creators[:8]
    ]
    return render(request, "dashboard.html", {
        "recommendations": shuffle_recommendations(request, recommendations),
        "gallery": dashboard_projects(request),
        "labels": ["Предыдущие рекомендации", "Следующие рекомендации"],
        "page_class": "home-page",
    })


def shuffle_recommendations(request, cards):
    shuffle(cards)
    order = [f"{kind}:{card['id']}" for kind, card in cards]
    previous_order = request.session.get("dashboard_recommendation_order", [])
    if len(cards) > 1 and order == previous_order:
        cards.append(cards.pop(0))
        order.append(order.pop(0))
    if order != previous_order:
        request.session["dashboard_recommendation_order"] = order
    return cards


def dashboard_projects(request):
    limit = 4
    previous_ids = request.session.get("dashboard_work_ids", [])
    projects = other_projects(request.user).order_by("?")
    selected = list(projects.exclude(pk__in=previous_ids)[:limit])
    remaining = limit - len(selected)
    if remaining and previous_ids:
        selected.extend(projects.filter(pk__in=previous_ids)[:remaining])
    selected_ids = [work.pk for work in selected]
    if len(selected) > 1 and selected_ids == previous_ids:
        selected.append(selected.pop(0))
        selected_ids.append(selected_ids.pop(0))
    if selected_ids != previous_ids:
        request.session["dashboard_work_ids"] = selected_ids
    return selected


def prototype(request):
    return render(request, "prototype.html")
