from django import forms
from django.contrib import admin

from .models import Task, TaskApplication, TaskPosition


class PositionInline(admin.TabularInline):
    model = TaskPosition
    extra = 0
    min_num = 1


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    inlines = [PositionInline]
    list_display = ("title", "author", "status", "deadline", "published_at", "created_at")
    list_filter = ("status", "positions__category")
    list_select_related = ("author",)
    search_fields = ("title", "author__nickname")

class TaskApplicationAdminForm(forms.ModelForm):
    class Meta:
        model = TaskApplication
        fields = ("message", "amount")
        labels = {"amount": "Предлагаемая сумма, ₽"}

@admin.register(TaskApplication)
class TaskApplicationAdmin(admin.ModelAdmin):
    form = TaskApplicationAdminForm
    fields = ("task_title", "creator_nickname", "created_at", "message", "amount")
    readonly_fields = ("task_title", "creator_nickname", "created_at")
    list_display = ("task_title", "creator_nickname", "amount", "created_at")
    list_filter = ("created_at", "position__category")
    list_select_related = ("position__task", "creator__user")
    search_fields = ("position__task__title", "creator__user__nickname")

    @admin.display(description="Задание", ordering="position__task__title")
    def task_title(self, obj):
        return obj.task.title

    @admin.display(description="Креатор", ordering="creator__user__nickname")
    def creator_nickname(self, obj):
        return obj.creator.user.nickname

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
