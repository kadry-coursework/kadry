from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import ApplyForm
from .models import TaskApplication
from .services import submit_application
from .views import published_tasks, task_card


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def apply(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    card = task_card(task)
    role = request.GET.get("role", next((role[0] for role in card["roles"] if role[3]), ""))
    reply = TaskApplication.objects.filter(position__task=task, position__category__name=role,
                                           creator__user=request.user).first()
    initial = {"role": role}
    if reply:
        initial.update(message=reply.message, amount=round(reply.amount))
    form = ApplyForm(request.POST if request.method == "POST" else None, task=card, initial=initial)
    if form.is_valid():
        try:
            submit_application(task_id=pk, user=request.user, role=form.cleaned_data["role"], message=form.cleaned_data["message"],
                               amount=form.cleaned_data["amount"])
        except ValidationError as error:
            form.add_error(None, error)
        else:
            return redirect("applications")
    return render(request, "tasks/apply.html", {"task": card, "form": form})
