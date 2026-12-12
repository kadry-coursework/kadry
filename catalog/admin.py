from django.contrib import admin

from .models import CreatorCategory, CreatorProfile, Service


@admin.register(CreatorCategory)
class CreatorCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(CreatorProfile)
class CreatorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "category", "city")
    list_filter = ("category",)
    list_select_related = ("user", "category")
    search_fields = ("user__nickname", "city")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "profile", "min_hourly_rate", "max_hourly_rate", "is_active")
    list_filter = ("is_active",)
    list_select_related = ("profile__user",)
    search_fields = ("title", "profile__user__nickname")
