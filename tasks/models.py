from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from catalog.models import CreatorCategory, CreatorProfile


class Task(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="tasks",
        verbose_name="Автор",
    )
    category = models.ForeignKey(
        CreatorCategory,
        on_delete=models.PROTECT,
        related_name="tasks",
        verbose_name="Специальность",
    )
    title = models.CharField("Название задания", max_length=100)
    description = models.TextField("Описание идеи")
    city = models.CharField("Город", max_length=100)
    deadline = models.DateField("Срок выполнения")
    requirements = models.TextField("Условия и ожидаемый результат", blank=True)
    reference = models.URLField("Ссылка на референсы", blank=True)
    count = models.PositiveSmallIntegerField(
        "Количество участников",
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
    )
    budget_min = models.DecimalField(
        "Бюджет от, ₽",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    budget_max = models.DecimalField(
        "Бюджет до, ₽",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    published_at = models.DateTimeField("Опубликовано", null=True, blank=True, db_index=True, editable=False)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Задание"
        verbose_name_plural = "Задания"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(count__gte=1, count__lte=20),
                name="tasks_valid_participant_count",
            ),
            models.CheckConstraint(
                condition=models.Q(budget_min__gte=0, budget_max__gte=models.F("budget_min")),
                name="tasks_valid_budget_range",
                violation_error_message=(
                    "Минимальный бюджет должен быть неотрицательным и не выше максимального."
                ),
            ),
        ]


class TaskApplication(models.Model):
    task = models.ForeignKey(Task, on_delete=models.PROTECT, related_name="applications")
    creator = models.ForeignKey(
        CreatorProfile, on_delete=models.PROTECT, related_name="task_applications",
    )
    message = models.TextField("Сообщение организатору")
    amount = models.DecimalField("Предлагаемая сумма", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("Отправлен", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Отклик"
        verbose_name_plural = "Отклики"
        constraints = [
            models.UniqueConstraint(fields=["task", "creator"], name="task_application_creator_unique"),
            models.CheckConstraint(condition=models.Q(amount__gte=0), name="task_application_nonnegative"),
        ]

    def __str__(self):
        return f"{self.task} — {self.creator}"


class ApplicationNotification(models.Model):
    application = models.OneToOneField(
        TaskApplication, on_delete=models.CASCADE, related_name="notification",
    )
    read_at = models.DateTimeField("Прочитано", null=True, blank=True)

    class Meta:
        ordering = ["-application__created_at", "-pk"]
        verbose_name = "Уведомление об отклике"
        verbose_name_plural = "Уведомления об откликах"
