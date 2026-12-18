from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.dispatch import receiver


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
        verbose_name="Аккаунт креатора",
    )
    specialties = models.ManyToManyField(CreatorCategory, blank=True, related_name="specialists")
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    company = models.CharField(max_length=120, blank=True)
    customer_bio = models.TextField(blank=True)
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


class PortfolioWork(models.Model):
    profile = models.ForeignKey(CreatorProfile, on_delete=models.CASCADE, related_name="works")
    title = models.CharField(max_length=100)
    genre = models.CharField(max_length=80, blank=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    about = models.TextField(blank=True)
    role = models.CharField(max_length=100, blank=True)
    contribution = models.TextField(blank=True)
    cover = models.ImageField(upload_to="covers/", blank=True)
    team = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="collaborations", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return self.title

    @property
    def preview(self):
        if self.cover:
            return self.cover.url
        photo = next(iter(self.photos.all()), None)
        return photo.image.url if photo else ""

    @property
    def extra_photos(self):
        first = 0 if self.cover else 1
        return self.photos.all()[first:first + 2]


class PortfolioPhoto(models.Model):
    work = models.ForeignKey(PortfolioWork, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="portfolio/")
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["work", "position"], name="unique_work_photo_order"),
        ]


def remove_photo_after_commit(field):
    if field and field.name:
        storage, name = field.storage, field.name
        transaction.on_commit(lambda: storage.delete(name))


@receiver(models.signals.post_delete, sender=CreatorProfile)
@receiver(models.signals.post_delete, sender=PortfolioWork)
@receiver(models.signals.post_delete, sender=PortfolioPhoto)
def remove_deleted_image(sender, instance, **kwargs):
    field = {CreatorProfile: "avatar", PortfolioWork: "cover", PortfolioPhoto: "image"}[sender]
    remove_photo_after_commit(getattr(instance, field))


class MediaFile(models.Model):
    name = models.CharField(max_length=255, primary_key=True)
    data = models.BinaryField()
    mime = models.CharField(max_length=40)
