from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from catalog.models import CreatorCategory
from wallets.services import balance_for

from .continuations import forget_review, get_review, remember_review
from .forms import PublicationForm, TaskForm
from .models import Task, TaskApplication
from .services import publication_fee, publish_task


def published_tasks():
    return Task.objects.filter(published_at__isnull=False).select_related("category", "author").order_by(
        "-published_at", "-pk",
    )


@require_safe
def task_list(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    city = request.GET.get("city", "")
    published = published_tasks()
    tasks = published
    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        tasks = tasks.filter(category__code=category)
    if city:
        tasks = tasks.filter(city=city)
    return render(request, "tasks/list.html", {
        "tasks": tasks,
        "categories": CreatorCategory.objects.all(),
        "cities": published.order_by("city").values_list("city", flat=True).distinct(),
        "query": query,
        "selected_category": category,
        "selected_city": city,
    })


@require_safe
def task_detail(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    return render(request, "tasks/detail.html", {"task": task})


@login_required(login_url="login")
@require_safe
def mine(request):
    return render(request, "orders/mine.html", {
        "tasks": published_tasks().filter(author=request.user),
        "applications": TaskApplication.objects.filter(creator__user=request.user).select_related("task"),
    })


def _review(request, form, publication_key, error=""):
    fee = publication_fee(form.cleaned_data["budget"])
    balance = balance_for(request.user)
    return render(request, "tasks/review.html", {
        "form": form,
        "task": form.cleaned_data,
        "fee": fee,
        "balance": balance,
        "shortfall": max(fee - balance, Decimal("0.00")),
        "publication_key": publication_key,
        "publication_error": error,
    })


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def task_form(request):
    form = TaskForm(request.POST if request.method == "POST" else None)
    action = request.POST.get("action")
    if request.method != "POST" or action == "edit" or not form.is_valid():
        return render(request, "tasks/create.html", {"form": form})
    if action not in {"publish", "fund"}:
        return _review(request, form, uuid4())

    confirmation = PublicationForm(request.POST)
    if not confirmation.is_valid():
        return HttpResponseBadRequest("Откройте проверку задания заново.")
    publication_key = confirmation.cleaned_data["publication_key"]

    if action == "fund":
        remember_review(request.session, publication_key, form)
        return redirect("wallet_top_up_for_task", publication_key=publication_key)

    task = form.save(commit=False)
    task.deadline = form.cleaned_data["date"]
    task.budget_min = Decimal("0")
    task.budget_max = form.cleaned_data["budget"]
    try:
        task = publish_task(task=task, author=request.user, request_key=publication_key)
    except ValidationError as error:
        return _review(request, form, publication_key, error=error.messages[0])
    forget_review(request.session, publication_key)
    messages.success(request, "Задание опубликовано.")
    return redirect("task_detail", pk=task.pk)


@login_required(login_url="login")
@require_safe
def task_resume(request, publication_key):
    data = get_review(request.session, publication_key)
    if data is None:
        raise Http404("Проверка задания недоступна.")

    form = TaskForm(data)
    if not form.is_valid():
        return render(request, "tasks/create.html", {"form": form})
    return _review(request, form, publication_key)
