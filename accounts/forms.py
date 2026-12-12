from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import User


class LoginForm(forms.Form):
    nickname = forms.CharField(
        label="Никнейм",
        max_length=50,
        widget=forms.TextInput(attrs={"class": "field form-control", "autocomplete": "username"}),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "field form-control", "autocomplete": "current-password"}
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        data = super().clean()
        nickname = data.get("nickname")
        password = data.get("password")
        if nickname is not None and password is not None:
            self.user_cache = authenticate(self.request, nickname=nickname, password=password)
            if self.user_cache is None:
                raise ValidationError("Неверный никнейм или пароль.", code="invalid_login")
        return data

    def get_user(self):
        return self.user_cache


class RegistrationForm(forms.Form):
    email = forms.EmailField(
        label="Электронная почта",
        max_length=254,
        widget=forms.EmailInput(attrs={"class": "field form-control", "autocomplete": "email"}),
    )
    nickname = forms.RegexField(
        label="Никнейм",
        regex=r"^[A-Za-z0-9_.-]+$",
        min_length=3,
        max_length=50,
        help_text="От 3 до 50 символов. Латинские буквы, цифры, точка, дефис и подчёркивание.",
        widget=forms.TextInput(attrs={"class": "field form-control", "autocomplete": "username"}),
    )
    account_type = forms.ChoiceField(
        label="Тип аккаунта",
        choices=User.AccountType.choices,
        initial=User.AccountType.CUSTOMER,
        widget=forms.Select(attrs={"class": "field form-select"}),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "field form-control", "autocomplete": "new-password"}),
    )

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Этот email уже используется.")
        return email

    def clean_nickname(self):
        nickname = self.cleaned_data["nickname"]
        if User.objects.filter(nickname=nickname).exists():
            raise ValidationError("Этот никнейм уже занят.")
        return nickname

    def clean(self):
        data = super().clean()
        if "password" in data:
            user = User(email=data.get("email", ""), nickname=data.get("nickname", ""))
            try:
                validate_password(data["password"], user)
            except ValidationError as error:
                self.add_error("password", error)
        return data
