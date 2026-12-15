"""Presentation forms for the standalone frontend preview.

They validate only basic input shape. The shared backend must replace their
business rules and persistence when the projects are integrated.
"""

from django import forms

from .demo_data import CATEGORIES


TEXT = {"class": "field form-control"}
SELECT = {"class": "field form-select"}


class LoginForm(forms.Form):
    email = forms.EmailField(label="Электронная почта", widget=forms.EmailInput(attrs={**TEXT, "autocomplete": "email"}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput(attrs={**TEXT, "autocomplete": "current-password"}))


class RegisterForm(forms.Form):
    mode = forms.ChoiceField(choices=[("creator", "Режим креатора"), ("customer", "Режим заказчика")])
    email = forms.EmailField(label="Электронная почта", widget=forms.EmailInput(attrs={**TEXT, "autocomplete": "email"}))
    nickname = forms.RegexField(label="Уникальный никнейм", regex=r"^[A-Za-z0-9_.-]+$", min_length=3, max_length=50,
                                widget=forms.TextInput(attrs={**TEXT, "autocomplete": "username"}))
    password = forms.CharField(label="Пароль", min_length=6,
                               widget=forms.PasswordInput(attrs={**TEXT, "autocomplete": "new-password"}))


class ProfileForm(forms.Form):
    display_name = forms.CharField(label="Имя или название", max_length=100, widget=forms.TextInput(attrs=TEXT))
    category = forms.ChoiceField(label="Специальность", choices=[("", "Выберите специальность"), *[(c, c) for c in CATEGORIES]],
                                 required=False, widget=forms.Select(attrs=SELECT))
    city = forms.CharField(label="Город", max_length=100, widget=forms.TextInput(attrs=TEXT))
    bio = forms.CharField(label="О себе", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))


class ServiceForm(forms.Form):
    title = forms.CharField(label="Название услуги", max_length=100, widget=forms.TextInput(attrs=TEXT))
    description = forms.CharField(label="Описание", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))
    price = forms.DecimalField(label="Стоимость, ₽", min_value=0, max_digits=12, decimal_places=2,
                               widget=forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}))


class TaskForm(forms.Form):
    title = forms.CharField(label="Название задания", max_length=100, widget=forms.TextInput(attrs=TEXT))
    description = forms.CharField(label="Описание идеи", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))
    city = forms.CharField(label="Город", max_length=100, widget=forms.TextInput(attrs=TEXT))
    date = forms.DateField(label="Дата съёмки", widget=forms.DateInput(format="%Y-%m-%d", attrs={**TEXT, "type": "date"}))
    requirements = forms.CharField(label="Условия и ожидаемый результат", widget=forms.Textarea(attrs={**TEXT, "rows": 4}))
    reference = forms.URLField(label="Ссылка на референсы", required=False, widget=forms.URLInput(attrs=TEXT))
    category = forms.ChoiceField(label="Специальность", choices=[("", "Выберите"), *[(c, c) for c in CATEGORIES]],
                                 widget=forms.Select(attrs=SELECT))
    count = forms.IntegerField(label="Количество участников", min_value=1, max_value=20,
                               initial=1, widget=forms.NumberInput(attrs={**TEXT, "min": 1, "max": 20}))
    budget = forms.DecimalField(label="Бюджет на работу, ₽", min_value=0, max_digits=12, decimal_places=2,
                                widget=forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}))


class ApplyForm(forms.Form):
    role = forms.ChoiceField(label="Специальность", choices=[], widget=forms.Select(attrs=SELECT))
    message = forms.CharField(label="Сообщение организатору", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))
    amount = forms.DecimalField(label="Предлагаемая сумма, ₽", min_value=0, max_digits=12, decimal_places=2,
                                widget=forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}))

    def __init__(self, *args, task=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [("", "Выберите позицию"), *[(role[0], role[0]) for role in task["roles"]]] if task else []
