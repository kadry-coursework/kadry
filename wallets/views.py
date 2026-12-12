from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from tasks.continuations import get_review

from .forms import TopUpForm
from .services import balance_for, top_up


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def top_up_view(request, publication_key=None):
    if publication_key is None:
        return_url = reverse("profile")
    else:
        if get_review(request.session, publication_key) is None:
            raise Http404("Проверка задания недоступна.")
        return_url = reverse("task_resume", kwargs={"publication_key": publication_key})

    form = TopUpForm(
        request.POST if request.method == "POST" else None,
        initial={"top_up_key": uuid4()},
    )
    if request.method == "POST" and form.is_valid():
        try:
            top_up(
                request.user,
                amount=form.cleaned_data["top_up_amount"],
                request_key=form.cleaned_data["top_up_key"],
            )
        except ValidationError as error:
            form.add_error("top_up_amount", error)
        else:
            messages.success(request, "Демобаланс пополнен.")
            return redirect(return_url)

    return render(request, "wallets/top_up.html", {
        "form": form,
        "balance": balance_for(request.user),
        "return_url": return_url,
        "for_task": publication_key is not None,
    })
