from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "deadline", "published_at", "created_at")
    list_filter = ("category",)
    list_select_related = ("author", "category")
    search_fields = ("title", "author__nickname")
