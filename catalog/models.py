from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class CreatorCategory(models.Model):
    code = models.SlugField("Код", max_length=30, unique=True)
    name = models.CharField("Название", max_length=50, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]
        verbose_name = "Категория креатора"
        verbose_name_plural = "Категории креаторов"


class CreatorProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="creator_profile",
        limit_choices_to={"account_type": "creator"},
        verbose_name="Аккаунт креатора",
    )
    category = models.ForeignKey(
        CreatorCategory,
        on_delete=models.PROTECT,
        related_name="profiles",
        verbose_name="Категория",
    )
    city = models.CharField("Город", max_length=100, blank=True)
    description = models.TextField("Описание", blank=True)

    def __str__(self):
        return self.user.nickname

    class Meta:
        verbose_name = "Профиль креатора"
        verbose_name_plural = "Профили креаторов"


class Service(models.Model):
    profile = models.ForeignKey(
        CreatorProfile,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name="Профиль",
    )
    title = models.CharField("Название", max_length=150)
    description = models.TextField("Описание", blank=True)
    min_hourly_rate = models.DecimalField(
        "Ставка от, ₽/ч",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    max_hourly_rate = models.DecimalField(
        "Ставка до, ₽/ч",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    terms = models.TextField("Условия", blank=True)
    is_active = models.BooleanField("Активна", default=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["title", "id"]
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    min_hourly_rate__gte=0,
                    max_hourly_rate__gte=models.F("min_hourly_rate"),
                ),
                name="catalog_service_valid_hourly_rates",
                violation_error_message=(
                    "Минимальная ставка должна быть неотрицательной и не выше максимальной."
                ),
            ),
        ]
