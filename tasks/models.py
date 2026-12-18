from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.dispatch import receiver

from catalog.models import CreatorCategory, CreatorProfile, remove_photo_after_commit


class Task(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="tasks",
        verbose_name="Автор",
    )

    class Status(models.TextChoices):
        ACTIVE = "active", "Активно"
        COMPLETED = "completed", "Завершено"

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    cover = models.ImageField(upload_to="tasks/", blank=True)
    title = models.CharField("Название задания", max_length=100)
    description = models.TextField("Описание идеи")
    city = models.CharField("Город", max_length=100)
    deadline = models.DateField("Дата съёмки")
    requirements = models.TextField("Условия и ожидаемый результат", blank=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    published_at = models.DateTimeField("Опубликовано", null=True, blank=True, db_index=True, editable=False)

    def __str__(self):
        return self.title

    class Meta:
        indexes = [models.Index(fields=["author", "status"]), models.Index(fields=["status", "deadline"])]
        ordering = ["-created_at", "-pk"]
        verbose_name = "Задание"
        verbose_name_plural = "Задания"


class TaskPhoto(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="tasks/")

    class Meta:
        ordering = ["pk"]


class TaskPosition(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="positions")
    category = models.ForeignKey(CreatorCategory, on_delete=models.PROTECT, related_name="positions")
    count = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(20)])
    budget_min = models.DecimalField(max_digits=12, decimal_places=2)
    budget_max = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(fields=["task", "category"], name="unique_task_category"),
            models.CheckConstraint(condition=models.Q(count__range=(1, 20)), name="position_capacity"),
            models.CheckConstraint(condition=models.Q(budget_min__gte=0, budget_max__gte=models.F("budget_min")),
                                   name="position_budget_range"),
        ]

    def __str__(self):
        return f"{self.task} — {self.category}"


class TaskApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "На рассмотрении"
        ACCEPTED = "accepted", "В команде"

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    position = models.ForeignKey(TaskPosition, on_delete=models.PROTECT, related_name="applications")
    creator = models.ForeignKey(
        CreatorProfile, on_delete=models.PROTECT, related_name="task_applications",
    )
    message = models.TextField("Сообщение организатору")
    amount = models.DecimalField("Предлагаемая сумма", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("Отправлен", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["position", "status"])]
        verbose_name = "Отклик"
        verbose_name_plural = "Отклики"
        constraints = [
            models.UniqueConstraint(fields=["position", "creator"], name="position_application_creator_unique"),
            models.CheckConstraint(condition=models.Q(amount__gte=0), name="task_application_nonnegative"),
        ]

    @property
    def task(self):
        return self.position.task

    @property
    def task_id(self):
        return self.position.task_id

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


class CreatorNotification(models.Model):
    class Kind(models.TextChoices):
        ACCEPTED = "accepted", "Принятие в команду"
        COMPLETED = "completed", "Завершение задания"

    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["recipient", "task", "kind"], name="unique_creator_task_notice"),
        ]


class TeamMember(models.Model):
    application = models.OneToOneField(TaskApplication, on_delete=models.PROTECT, related_name="membership")
    joined_at = models.DateTimeField(auto_now_add=True)


class Chat(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="chats")
    key = models.CharField(max_length=48)
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, through="ChatMember", related_name="chats")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["task", "key"], name="unique_task_channel")]


class ChatMember(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["chat", "user"], name="unique_chat_member")]


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    body = models.CharField(max_length=2000)
    sent_at = models.DateTimeField(auto_now_add=True)
    client_id = models.UUIDField()

    class Meta:
        ordering = ["pk"]
        indexes = [models.Index(fields=["chat", "id"])]
        constraints = [
            models.UniqueConstraint(fields=["chat", "sender", "client_id"], name="unique_chat_delivery"),
            models.CheckConstraint(condition=~models.Q(body=""), name="nonempty_message"),
        ]


class Review(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="reviews")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="written_reviews")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.CharField(max_length=1000)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["task", "author", "recipient"], name="one_review_per_teammate"),
            models.CheckConstraint(condition=models.Q(rating__range=(1, 5)), name="review_rating_range"),
            models.CheckConstraint(condition=~models.Q(author=models.F("recipient")), name="no_self_review"),
        ]


@receiver(models.signals.post_delete, sender=Task)
@receiver(models.signals.post_delete, sender=TaskPhoto)
def cleanup_task_photo(sender, instance, **kwargs):
    remove_photo_after_commit(instance.cover if sender is Task else instance.image)
