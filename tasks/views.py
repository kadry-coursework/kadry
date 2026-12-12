from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_safe

from .forms import TaskForm


@login_required(login_url="login")
@require_safe
def mine(request):
    return render(request, "orders/mine.html")


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def task_form(request):
    form = TaskForm(request.POST if request.method == "POST" else None)

    if request.method == "POST" and request.POST.get("action") != "edit" and form.is_valid():
        return render(request, "tasks/review.html", {"form": form, "task": form.cleaned_data})

    return render(request, "tasks/create.html", {"form": form})
