from django.core.exceptions import ValidationError
from django.db import transaction

from catalog.models import CreatorProfile
from .models import ApplicationNotification, Chat, CreatorNotification, Task, TaskApplication, TeamMember


@transaction.atomic
def submit_application(*, task_id, user, role, message, amount):
    task = Task.objects.select_for_update().get(pk=task_id)
    if not task.published_at or task.status != Task.Status.ACTIVE:
        raise ValidationError("Задание недоступно для откликов.")
    if user.is_blocked or user.account_type != "creator" or task.author_id == user.pk:
        raise ValidationError("Нельзя откликнуться на это задание.")
    position = task.positions.filter(category__name=role).first()
    if not position or position.applications.filter(membership__isnull=False).count() >= position.count:
        raise ValidationError("На эту позицию нет свободных мест.")
    creator = CreatorProfile.objects.filter(user=user, specialties=position.category).first()
    if not creator:
        raise ValidationError("Сначала укажите эту специальность в профиле.")
    if position.applications.filter(creator=creator, membership__isnull=False).exists():
        raise ValidationError("Ваш отклик уже принят.")
    application, created = TaskApplication.objects.update_or_create(
        position=position, creator=creator, defaults={"message": message, "amount": amount},
    )
    if created:
        ApplicationNotification.objects.create(application=application)
    return application


def accept_candidate(task, reply):
    # The caller locks the task until membership and channels are committed.
    position = reply.position
    if reply.status == TaskApplication.Status.ACCEPTED:
        return
    if position.applications.filter(membership__isnull=False).count() >= position.count:
        raise ValidationError("Все места на этой позиции заняты.")
    if not reply.creator.user.is_active or reply.creator.user.is_blocked:
        raise ValidationError("Профиль недоступен.")
    TeamMember.objects.create(application=reply)
    reply.status = TaskApplication.Status.ACCEPTED
    reply.save(update_fields=["status"])
    ids = set(TeamMember.objects.filter(application__position__task=task).values_list(
        "application__creator__user_id", flat=True,
    ))
    ids.add(task.author_id)
    newcomer = reply.creator.user_id
    for other in ids - {newcomer}:
        low, high = sorted((newcomer, other))
        chat, created = Chat.objects.get_or_create(task=task, key=f"{low}-{high}")
        if created:
            chat.members.add(low, high)
    if len(ids) >= 3:
        group, _ = Chat.objects.get_or_create(task=task, key="group")
        group.members.add(*ids)
    CreatorNotification.objects.get_or_create(
        task=task, recipient_id=newcomer, kind=CreatorNotification.Kind.ACCEPTED,
    )


def complete_task(task):
    # The caller locks the task until the status and notifications are committed.
    task.status = Task.Status.COMPLETED
    task.save(update_fields=["status"])
    recipients = TeamMember.objects.filter(application__position__task=task).order_by().values_list(
        "application__creator__user_id", flat=True,
    ).distinct()
    CreatorNotification.objects.bulk_create(
        [CreatorNotification(task=task, recipient_id=recipient, kind=CreatorNotification.Kind.COMPLETED)
         for recipient in recipients],
        ignore_conflicts=True,
    )
