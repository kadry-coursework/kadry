from django.contrib import admin

from .uploads import Avatar, Photo
from .models import CreatorCategory, CreatorProfile, PortfolioWork, PortfolioPhoto, Service


@admin.register(CreatorCategory)
class CreatorCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


class PhotoAdmin(admin.ModelAdmin):
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name in ("avatar", "cover", "image"):
            field = Avatar if db_field.name == "avatar" else Photo
            return field(required=not db_field.blank, label=db_field.verbose_name,
                         help_text=f"JPG, JPEG, PNG или WebP до {field.size_label}")
        return super().formfield_for_dbfield(db_field, request, **kwargs)


@admin.register(CreatorProfile)
class CreatorProfileAdmin(PhotoAdmin):
    list_display = ("user", "city")
    list_filter = ("specialties",)
    list_select_related = ("user",)
    search_fields = ("user__nickname", "city")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "profile", "min_hourly_rate", "max_hourly_rate", "is_active")
    list_filter = ("is_active",)
    list_select_related = ("profile__user",)
    search_fields = ("title", "profile__user__nickname")

admin.site.register(PortfolioWork, PhotoAdmin)
admin.site.register(PortfolioPhoto, PhotoAdmin)
