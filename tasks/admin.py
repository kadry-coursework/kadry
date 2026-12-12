from django import forms
from django.contrib import admin

from .models import Task, TaskApplication


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "deadline", "published_at", "created_at")
    list_filter = ("category",)
    list_select_related = ("author", "category")
    search_fields = ("title", "author__nickname")

class TaskApplicationAdminForm(forms.ModelForm):
    class Meta:
        model = TaskApplication
        fields = ("message", "amount")
        labels = {"amount": "Предлагаемая сумма, ₽"}

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if "amount" in self.changed_data:
            if amount != amount.to_integral_value():
                raise forms.ValidationError("Укажите сумму в целых рублях.")
            task = self.instance.task
            if not task.budget_min <= amount <= task.budget_max:
                raise forms.ValidationError("Укажите сумму в пределах бюджета задания.")
        return amount


@admin.register(TaskApplication)
class TaskApplicationAdmin(admin.ModelAdmin):
    form = TaskApplicationAdminForm
    fields = ("task_title", "creator_nickname", "created_at", "message", "amount")
    readonly_fields = ("task_title", "creator_nickname", "created_at")
    list_display = ("task_title", "creator_nickname", "amount", "created_at")
    list_filter = ("created_at", "task__category")
    list_select_related = ("task", "creator__user")
    search_fields = ("task__title", "creator__user__nickname")

    @admin.display(description="Задание", ordering="task__title")
    def task_title(self, obj):
        return obj.task.title

    @admin.display(description="Креатор", ordering="creator__user__nickname")
    def creator_nickname(self, obj):
        return obj.creator.user.nickname

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
