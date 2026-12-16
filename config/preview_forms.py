"""Presentation forms for the standalone frontend preview.

They validate only basic input shape. The shared backend must replace their
business rules and persistence when the projects are integrated.
"""

import base64

from django import forms

from .demo_data import CATEGORIES


TEXT = {"class": "field form-control"}
SELECT = {"class": "field form-select"}


MODES = [("creator", "Режим креатора"), ("customer", "Режим заказчика")]


class PreviewPhoto(forms.FileField):
    """Keep small demo images in the existing server-side session."""

    def clean(self, data, initial=None):
        upload = super().clean(data)
        if not upload:
            return initial or ""
        if upload.size > 500 * 1024:
            raise forms.ValidationError("Выберите фотографию до 500 КБ.")
        raw = upload.read()
        if raw.startswith(bytes.fromhex("ffd8ff")):
            mime = "jpeg"
        elif raw.startswith(bytes.fromhex("89504e470d0a1a0a")):
            mime = "png"
        elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
            mime = "webp"
        else:
            raise forms.ValidationError("Поддерживаются JPG, PNG и WebP.")
        return f"data:image/{mime};base64," + base64.b64encode(raw).decode("ascii")


class WorkForm(forms.Form):
    cover = PreviewPhoto(label="Обложка (JPG, PNG или WebP до 500 КБ)", required=False)
    genre = forms.CharField(label="Жанр", max_length=80, required=False, widget=forms.TextInput(attrs=TEXT))
    title = forms.CharField(label="Название работы", max_length=100, widget=forms.TextInput(attrs=TEXT))
    material = forms.URLField(required=False, label="Ссылка на материалы", widget=forms.URLInput(attrs=TEXT))
    team = forms.CharField(label="Команда", max_length=250, required=False, widget=forms.TextInput(attrs=TEXT))


    def clean(self):
        data = super().clean()
        if not (data.get("cover") or self.initial.get("cover") or data.get("material")):
            raise forms.ValidationError("Добавьте обложку или ссылку на материалы.")
        return data


class LoginForm(forms.Form):
    mode = forms.ChoiceField(choices=MODES, required=False)
    email = forms.EmailField(label="Электронная почта", widget=forms.EmailInput(attrs={**TEXT, "autocomplete": "email"}))
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput(attrs={**TEXT, "autocomplete": "current-password"}))


class RegisterForm(forms.Form):
    mode = forms.ChoiceField(choices=MODES)
    email = forms.EmailField(label="Электронная почта", widget=forms.EmailInput(attrs={**TEXT, "autocomplete": "email"}))
    nickname = forms.RegexField(label="Уникальный никнейм", regex=r"^[A-Za-z0-9_.-]+$", min_length=3, max_length=50,
                                widget=forms.TextInput(attrs={**TEXT, "autocomplete": "username"}))
    password = forms.CharField(label="Пароль", min_length=6,
                               widget=forms.PasswordInput(attrs={**TEXT, "autocomplete": "new-password"}))


class ProfileForm(forms.Form):
    first_name = forms.CharField(label="Имя", max_length=80, required=False)
    last_name = forms.CharField(label="Фамилия", max_length=80, required=False)
    nick = forms.RegexField(label="Имя пользователя", regex=r"^[A-Za-z0-9_.-]+$", max_length=80)
    city = forms.CharField(label="Город", max_length=100, required=False)
    specialties = forms.MultipleChoiceField(
        required=False, widget=forms.CheckboxSelectMultiple,
        choices=[(c, c) for c in dict.fromkeys([*CATEGORIES, "Ретушёр", "Видеограф", "Режиссёр",
                                                "Продюсер", "Арт-директор", "Парикмахер", "Ассистент"])],
    )
    company = forms.CharField(label="Компания / проект", max_length=120, required=False)
    bio = forms.CharField(label="О себе", max_length=500, required=False, widget=forms.Textarea)
    avatar = PreviewPhoto(required=False)
    remove_avatar = forms.BooleanField(required=False)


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
