from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from wallets.models import WalletOperation
from wallets.services import lock_wallet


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
