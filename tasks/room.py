from uuid import UUID

from django.contrib import messages as alerts
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_safe

from .models import Chat, Message, Review, Task, TaskApplication, TeamMember
from .services import accept_candidate
from .views import published_tasks, task_card


@login_required(login_url="login")
@require_safe
def messages(request):
    tasks = published_tasks().filter(chats__members=request.user).distinct()
    return render(request, "orders/messages.html", {"tasks": tasks})


@transaction.atomic
def manage_team(request, pk):
    task = get_object_or_404(Task.objects.select_for_update(), pk=pk, author=request.user,
                             published_at__isnull=False)
    if request.user.is_blocked or request.user.account_type != "customer":
        raise PermissionDenied
    if task.status == Task.Status.ACTIVE:
        if request.POST.get("action") == "complete":
            task.status = Task.Status.COMPLETED
            task.save(update_fields=["status"])
        else:
            reply_id = request.POST.get("accept", "")
            if not reply_id.isdecimal() or len(reply_id) > 18:
                raise Http404
            reply = get_object_or_404(TaskApplication, pk=reply_id, position__task=task)
            try:
                accept_candidate(task, reply)
            except ValidationError as error:
                alerts.error(request, error.messages[0])
    return redirect(reverse("room", query={"task": task.pk}) + "#team")


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
def room(request):
    pk = request.GET.get("task", "")
    if not pk.isdecimal() or len(pk) > 18:
        raise Http404
    if request.method == "POST" and "review" not in request.POST:
        return manage_team(request, pk)
    task = get_object_or_404(published_tasks(), pk=pk)
    organizer = task.author_id == request.user.pk
    members = TeamMember.objects.filter(application__position__task=task).select_related(
        "application__creator__user", "application__position__category",
    )
    people = {task.author_id: {"name": task.author.nickname, "role": "Организатор"}}
    for member in members:
        reply = member.application
        person = reply.creator
        people[person.user_id] = {
            "name": person.user.nickname, "role": reply.position.category.name,
            "creator_id": person.pk, "image": person.avatar.url if person.avatar else "",
        }
    if request.user.pk not in people:
        raise Http404
    if request.method == "POST":
        recipient = request.POST.get("review", "")
        if task.status != "completed" or request.user.is_blocked or recipient not in {
            str(uid) for uid in people if uid != request.user.pk
        }:
            raise PermissionDenied
        text = request.POST.get("text", "").strip()
        rating = request.POST.get("rating")
        if rating in {"1", "2", "3", "4", "5"} and 0 < len(text) <= 1000 and "\x00" not in text:
            Review.objects.update_or_create(task=task, author=request.user, recipient_id=recipient,
                                            defaults={"rating": int(rating), "text": text})
        else:
            alerts.error(request, "Выберите оценку и напишите отзыв до 1000 символов.")
        return redirect(reverse("room", query={"task": task.pk}) + "#team")
    for review in task.reviews.filter(author=request.user):
        if review.recipient_id in people:
            people[review.recipient_id]["review"] = review
    for uid, person in people.items():
        person["uid"] = uid
        person.update(self=uid == request.user.pk, initials=person["name"][:1].upper())
    channels = []
    for chat in task.chats.filter(members=request.user).prefetch_related("members"):
        if chat.key == "group":
            channels.insert(0, {"name": "Общий чат", "role": "Вся команда", "key": chat.pk, "initials": "К"})
        else:
            other = next(u for u in chat.members.all() if u.pk != request.user.pk)
            people[other.pk]["key"] = chat.pk
            channels.append(people[other.pk])
    replies = TaskApplication.objects.filter(position__task=task).select_related(
        "creator__user", "position__category",
    ) if organizer else []
    return render(request, "orders/room.html", {
        "task": task_card(task), "organizer": organizer, "team": list(people.values()),
        "channels": channels, "applications": replies, "owner_channel": people[task.author_id].get("key"),
        "can_manage": organizer and request.user.account_type == "customer" and task.status == "active",
    })


@login_required(login_url="login")
@require_http_methods(["GET", "POST"])
def history(request, pk):
    chat = get_object_or_404(Chat, pk=pk, members=request.user)
    if request.method == "POST":
        body = request.POST.get("message", "").strip()
        try:
            client_id = UUID(request.POST.get("client_id", ""))
        except ValueError:
            return JsonResponse({"error": "Некорректный идентификатор"}, status=400)
        if not body or len(body) > 2000 or "\x00" in body:
            return JsonResponse({"error": "Допустимо от 1 до 2000 символов"}, status=400)
        with transaction.atomic():
            task = Task.objects.select_for_update().get(pk=chat.task_id)
            if task.status != "active" or request.user.is_blocked:
                raise PermissionDenied
            message, _ = Message.objects.get_or_create(
                chat=chat, sender=request.user, client_id=client_id, defaults={"body": body},
            )
        return JsonResponse({"id": message.pk})
    after = request.GET.get("after", "0")
    if not after.isdecimal() or len(after) > 18:
        return JsonResponse({"error": "Некорректная позиция"}, status=400)
    rows = chat.messages.filter(pk__gt=int(after)).select_related("sender")[:100]
    return JsonResponse({"messages": [
        {"id": m.pk, "body": m.body, "name": m.sender.nickname, "own": m.sender_id == request.user.pk,
         "time": m.sent_at.isoformat()} for m in rows
    ]})
