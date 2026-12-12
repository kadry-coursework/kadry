from decimal import Decimal

from django.conf import settings
from django.db import models


MAX_BALANCE = Decimal("9999999999.99")


class Wallet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="wallet",
        verbose_name="Аккаунт",
    )
    balance = models.DecimalField("Баланс", max_digits=12, decimal_places=2, default=Decimal("0"))

    class Meta:
        verbose_name = "Кошелёк"
        verbose_name_plural = "Кошельки"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(balance__gte=0),
                name="wallet_balance_nonnegative",
            ),
        ]


class WalletOperation(models.Model):
    class Kind(models.TextChoices):
        TOP_UP = "top_up", "Демопополнение"
        PUBLICATION = "publication", "Комиссия за публикацию"
        APPLICATION = "application", "Комиссия за отклик"
        RESET = "reset", "Обнуление администратором"
        ADJUSTMENT = "adjustment", "Изменение администратором"

    wallet = models.ForeignKey(Wallet, on_delete=models.PROTECT, related_name="operations")
    task = models.OneToOneField(
        "tasks.Task", on_delete=models.PROTECT, null=True, blank=True,
        related_name="publication_payment",
        verbose_name="Задание",
    )
    application = models.OneToOneField(
        "tasks.TaskApplication", on_delete=models.PROTECT, null=True, blank=True,
        related_name="payment", verbose_name="Отклик",
    )
    kind = models.CharField("Операция", max_length=20, choices=Kind.choices)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="admin_wallet_operations",
        verbose_name="Администратор",
    )
    request_key = models.UUIDField()
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["wallet", "kind", "request_key"], name="wallet_operation_request_unique",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(kind="top_up", task__isnull=True, application__isnull=True, amount__gt=0)
                    | models.Q(kind="publication", task__isnull=False, application__isnull=True, amount__gte=0)
                    | models.Q(kind="application", task__isnull=True, application__isnull=False, amount__gt=0)
                    | models.Q(kind="reset", task__isnull=True, application__isnull=True, amount__gt=0, performed_by__isnull=False)
                    | (models.Q(kind="adjustment", task__isnull=True, application__isnull=True, performed_by__isnull=False)
                       & ~models.Q(amount=0))
                ),
                name="wallet_operation_valid_amount_and_task",
            ),
        ]
