from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from .models import ApplicationNotification, CreatorNotification


def notifications_for(user):
    return ApplicationNotification.objects.filter(application__position__task__author=user)


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "unread_application_count": (
            notifications_for(request.user).filter(read_at__isnull=True).count()
            + CreatorNotification.objects.filter(recipient=request.user, read_at__isnull=True).count()
        ),
    }


@login_required(login_url="login")
@require_safe
def notifications(request):
    received = notifications_for(request.user).select_related(
        "application__position__task", "application__creator__user",
    )
    cards = [{
        "title": f"Отклик на «{notice.application.task.title}»",
        "nickname": notice.application.creator.user.nickname,
        "created_at": notice.application.created_at,
        "read_at": notice.read_at,
        "action": reverse("notification_open", args=[notice.pk]),
        "button": "Посмотреть отклик",
    } for notice in received]
    creator_notices = CreatorNotification.objects.filter(recipient=request.user).select_related("task__author")
    for notice in creator_notices:
        accepted = notice.kind == CreatorNotification.Kind.ACCEPTED
        cards.append({
            "title": f"Вас приняли в команду задания «{notice.task.title}»" if accepted
            else f"Задание «{notice.task.title}» завершено",
            "nickname": notice.task.author.nickname,
            "created_at": notice.created_at,
            "read_at": notice.read_at,
            "action": reverse("creator_notification_open", args=[notice.pk]),
            "button": "Перейти в чат" if accepted else "Открыть задание",
        })
    cards.sort(key=lambda card: card["created_at"], reverse=True)
    return render(request, "orders/notifications.html", {"notifications": cards})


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


@login_required(login_url="login")
@require_POST
def open_creator_notification(request, pk):
    received = CreatorNotification.objects.filter(recipient=request.user)
    notification = get_object_or_404(received, pk=pk)
    if notification.read_at is None:
        received.filter(pk=pk, read_at__isnull=True).update(read_at=timezone.now())
    target = "chat" if notification.kind == CreatorNotification.Kind.ACCEPTED else "about"
    url = reverse("room", query={"task": notification.task_id})
    return redirect(f"{url}#{target}")
