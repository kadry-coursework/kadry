from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from wallets.services import balance_for

from .continuations import forget_application_review, get_application_review, remember_application_review
from .forms import ApplyForm, ApplicationConfirmationForm
from .models import TaskApplication
from .services import application_creator, application_fee, submit_application
from .views import published_tasks


def _review(request, task, form, review_key, error=""):
    fee = application_fee(task.budget_max)
    balance = balance_for(request.user)
    return render(request, "tasks/apply.html", {
        "task": task,
        "form": form,
        "review_key": review_key,
        "fee": fee,
        "balance": balance,
        "shortfall": max(fee - balance, Decimal("0.00")),
        "error": error,
    })


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def apply(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    try:
        creator = application_creator(task, request.user)
    except ValidationError as error:
        return render(request, "tasks/apply.html", {
            "task": task,
            "unavailable": error.messages[0],
        }, status=403)
    if TaskApplication.objects.filter(task=task, creator=creator).exists():
        messages.info(request, "Вы уже откликнулись на это задание.")
        return redirect("mine")

    form = ApplyForm(request.POST if request.method == "POST" else None, task=task)
    action = request.POST.get("action")
    if request.method != "POST" or action == "edit" or not form.is_valid():
        return render(request, "tasks/apply.html", {"task": task, "form": form})
    if action not in {"send", "fund"}:
        return _review(request, task, form, uuid4())

    confirmation = ApplicationConfirmationForm(request.POST)
    if not confirmation.is_valid():
        return HttpResponseBadRequest("Откройте проверку отклика заново.")
    review_key = confirmation.cleaned_data["review_key"]

    if action == "fund":
        remember_application_review(request.session, review_key, task.pk, form)
        return redirect("wallet_top_up_for_application", pk=task.pk, review_key=review_key)

    try:
        _, created = submit_application(
            task_id=task.pk,
            user=request.user,
            message=form.cleaned_data["message"],
            amount=form.cleaned_data["amount"],
        )
    except ValidationError as error:
        return _review(request, task, form, review_key, error=error.messages[0])

    forget_application_review(request.session, review_key)
    if created:
        messages.success(request, "Отклик отправлен.")
    else:
        messages.info(request, "Вы уже откликнулись на это задание.")
    return redirect("mine")


@login_required(login_url="login")
@require_safe
def resume_application(request, pk, review_key):
    data = get_application_review(request.session, review_key, pk)
    if data is None:
        raise Http404("Проверка отклика недоступна.")

    task = get_object_or_404(published_tasks(), pk=pk)
    try:
        creator = application_creator(task, request.user)
    except ValidationError as error:
        return render(request, "tasks/apply.html", {
            "task": task,
            "unavailable": error.messages[0],
        }, status=403)
    if TaskApplication.objects.filter(task=task, creator=creator).exists():
        return redirect("mine")

    form = ApplyForm(data, task=task)
    if not form.is_valid():
        return render(request, "tasks/apply.html", {"task": task, "form": form})
    return _review(request, task, form, review_key)


@login_required(login_url="login")
@require_safe
def received_applications(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    if task.author_id != request.user.pk:
        raise PermissionDenied
    return render(request, "tasks/applications.html", {
        "task": task,
        "applications": task.applications.select_related("creator__user"),
    })
