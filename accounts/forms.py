from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import User


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="Электронная почта",
        max_length=254,
        widget=forms.EmailInput(attrs={"class": "field form-control", "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "field form-control", "autocomplete": "current-password"}
        ),
    )
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверный email или пароль.",
    }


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
