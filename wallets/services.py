from decimal import Decimal
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import MAX_BALANCE, Wallet, WalletOperation


def balance_for(user):
    balance = Wallet.objects.filter(user=user).values_list("balance", flat=True).first()
    return balance if balance is not None else Decimal("0.00")


def lock_wallet(user):
    wallet, _ = Wallet.objects.select_for_update().get_or_create(user=user)
    return wallet


@transaction.atomic
def top_up(user, amount, request_key):
    wallet = lock_wallet(user)
    if wallet.operations.filter(kind=WalletOperation.Kind.TOP_UP, request_key=request_key).exists():
        return

    if amount <= 0 or wallet.balance + amount > MAX_BALANCE:
        raise ValidationError("Сумма пополнения превышает доступный лимит демобаланса.")

    wallet.balance += amount
    wallet.save(update_fields=["balance"])
    wallet.operations.create(kind=WalletOperation.Kind.TOP_UP, amount=amount, request_key=request_key)


@transaction.atomic
def adjust_wallet_balance(wallet_id, balance, actor):
    wallet = Wallet.objects.select_for_update().get(pk=wallet_id)
    change = balance - wallet.balance
    if not change:
        return

    wallet.balance = balance
    wallet.save(update_fields=["balance"])
    wallet.operations.create(
        kind=WalletOperation.Kind.ADJUSTMENT,
        amount=change,
        performed_by=actor,
        request_key=uuid4(),
    )
