from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email.strip())

    async def aget_by_natural_key(self, email):
        return await self.aget(email__iexact=email.strip())

    def create_user(self, email, nickname, password=None, **extra_fields):
        email = self.normalize_email(email).strip()
        nickname = nickname.strip()
        if not email or not nickname:
            raise ValueError("Укажите email и никнейм.")

        user = self.model(email=email, nickname=nickname, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nickname, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("Администратору нужны права is_staff и is_superuser.")
        return self.create_user(email, nickname, password, **extra_fields)


class User(AbstractUser):
    class AccountType(models.TextChoices):
        CUSTOMER = "customer", "Заказчик"
        CREATOR = "creator", "Креатор"

    username = None
    email = models.EmailField("Email", unique=True)
    nickname = models.CharField("Никнейм", max_length=50, unique=True)
    account_type = models.CharField(
        "Тип аккаунта",
        max_length=10,
        choices=AccountType.choices,
        default=AccountType.CUSTOMER,
    )
    is_blocked = models.BooleanField("Ограничен в действиях", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nickname"]

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        constraints = [
            models.UniqueConstraint(Lower("email"), name="accounts_user_email_ci_unique"),
        ]

    def __str__(self):
        return self.nickname
