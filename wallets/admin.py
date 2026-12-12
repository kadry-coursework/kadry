from django.contrib import admin

from .models import Wallet, WalletOperation
from .services import adjust_wallet_balance


class WalletOperationInline(admin.TabularInline):
    model = WalletOperation
    fields = readonly_fields = ("created_at", "kind", "amount", "task", "application", "performed_by")
    ordering = ("-created_at", "-pk")
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance")
    list_select_related = ("user",)
    search_fields = ("user__nickname", "user__email")
    readonly_fields = ("user",)
    inlines = [WalletOperationInline]

    def save_model(self, request, obj, form, change):
        if "balance" in form.changed_data:
            adjust_wallet_balance(obj.pk, obj.balance, actor=request.user)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
