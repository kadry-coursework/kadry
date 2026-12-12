from decimal import ROUND_HALF_UP, Decimal
from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorProfile
from wallets.models import WalletOperation
from wallets.services import lock_wallet

from .models import ApplicationNotification, Task, TaskApplication


def publication_fee(budget):
    budget = Decimal(budget)
    threshold = Decimal("5000")
    fee = min(budget, threshold) * Decimal("0.05")
    fee += max(budget - threshold, Decimal("0")) * Decimal("0.01")
    return min(fee, Decimal("349")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@transaction.atomic
def publish_task(*, task, author, request_key):
    wallet = lock_wallet(author)
    previous = wallet.operations.filter(
        kind=WalletOperation.Kind.PUBLICATION, request_key=request_key,
    ).select_related("task").first()
    if previous:
        return previous.task

    if author.is_blocked:
        raise PermissionDenied("Публикация заданий для аккаунта временно недоступна.")
    if task.count != 1:
        raise ValidationError("Индивидуальное задание можно опубликовать для одного исполнителя.")

    fee = publication_fee(task.budget_max)
    if wallet.balance < fee:
        raise ValidationError("Пополните демобаланс для оплаты комиссии.")

    task.author = author
    task.published_at = timezone.now()
    task.save()

    wallet.balance -= fee
    wallet.save(update_fields=["balance"])
    wallet.operations.create(
        kind=WalletOperation.Kind.PUBLICATION, task=task, amount=fee, request_key=request_key,
    )
    return task


def application_fee(budget):
    fee = Decimal(budget) * Decimal("0.02")
    return min(Decimal("149"), max(Decimal("49"), fee)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def application_creator(task, user):
    if user.is_blocked or user.account_type != User.AccountType.CREATOR:
        raise ValidationError("Отклик доступен креатору с активным профилем.")
    if task.author_id == user.pk:
        raise ValidationError("На своё задание откликнуться нельзя.")
    creator = CreatorProfile.objects.filter(user=user).first()
    if creator is None:
        raise ValidationError("Сначала заполните профиль креатора.")
    if creator.category_id != task.category_id:
        raise ValidationError("Специальность профиля должна совпадать со специальностью задания.")
    return creator


@transaction.atomic
def submit_application(*, task_id, user, message, amount):
    task = Task.objects.select_for_update().get(pk=task_id)
    if task.published_at is None:
        raise ValidationError("Задание недоступно для откликов.")
    creator = application_creator(task, user)
    previous = TaskApplication.objects.filter(task=task, creator=creator).first()
    if previous:
        return previous, False
    if not task.budget_min <= amount <= task.budget_max:
        raise ValidationError("Укажите сумму в пределах бюджета задания.")

    wallet = lock_wallet(user)
    fee = application_fee(task.budget_max)
    if wallet.balance < fee:
        raise ValidationError("Пополните демобаланс для отправки отклика.")

    application = TaskApplication.objects.create(
        task=task, creator=creator, message=message, amount=amount,
    )
    wallet.balance -= fee
    wallet.save(update_fields=["balance"])
    wallet.operations.create(
        kind=WalletOperation.Kind.APPLICATION,
        application=application,
        amount=fee,
        request_key=uuid4(),
    )
    ApplicationNotification.objects.create(application=application)
    return application, True
