from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from .models import ApplicationNotification


def notifications_for(user):
    return ApplicationNotification.objects.filter(application__position__task__author=user)


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "unread_application_count": notifications_for(request.user).filter(read_at__isnull=True).count(),
    }


@login_required(login_url="login")
@require_safe
def notifications(request):
    received = notifications_for(request.user).select_related(
        "application__position__task", "application__creator__user",
    )
    return render(request, "orders/notifications.html", {"notifications": received})


@login_required(login_url="login")
@require_POST
def open_notification(request, pk):
    received = notifications_for(request.user)
    notification = get_object_or_404(received.select_related("application__position"), pk=pk)
    if notification.read_at is None:
        received.filter(pk=pk, read_at__isnull=True).update(read_at=timezone.now())
    application = notification.application
    url = reverse("room", query={"task": application.task_id})
    return redirect(f"{url}#application-{application.pk}")
