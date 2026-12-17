from io import BytesIO
from uuid import uuid4

from django import forms
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

from accounts.models import User

from .models import CreatorCategory


TEXT = {"class": "field form-control"}


class Photo(forms.FileField):
    limit = 10 * 1024 * 1024
    size_label = "10 МБ"

    def clean(self, data, initial=None):
        if not data:
            return initial or None
        upload = super().clean(data)
        if upload.size > self.limit:
            raise forms.ValidationError(f"Размер фотографии не должен превышать {self.size_label}.")
        try:
            with Image.open(upload, formats=["JPEG", "PNG", "WEBP"]) as image:
                if image.width * image.height > 20000000:
                    raise forms.ValidationError("Максимум 20 мегапикселей.")
                clean = ImageOps.exif_transpose(image).convert("RGB")
                clean.thumbnail((1600, 1600))
                output = BytesIO()
                clean.save(output, "JPEG", quality=88)
        except (ValueError, OSError, Image.DecompressionBombError):
            raise forms.ValidationError("Выберите корректный файл JPG, PNG или WebP.")
        return ContentFile(output.getvalue(), name=f"{uuid4().hex}.jpg")


class Avatar(Photo):
    limit = 500 * 1024
    size_label = "500 КБ"


class Photos(forms.FileField):
    class Picker(forms.ClearableFileInput):
        allow_multiple_selected = True

    widget = Picker

    def clean(self, data, initial=None):
        if len(data or []) > 4:
            raise forms.ValidationError("Можно добавить до 4 фотографий.")
        return [Photo().clean(item) for item in data or []]


class WorkForm(forms.Form):
    cover = Photo(label="Обложка (JPG, PNG или WebP до 10 МБ)", required=False)
    genre = forms.CharField(label="Тип проекта", max_length=80, required=False, widget=forms.TextInput(attrs=TEXT))
    title = forms.CharField(label="Название работы", max_length=100, widget=forms.TextInput(attrs=TEXT))
    material = forms.URLField(required=False, label="Ссылка на материалы", widget=forms.URLInput(attrs=TEXT))
    photos = Photos(label="Фотографии", required=False)
    role = forms.CharField(label="Моя роль", max_length=80, widget=forms.TextInput(attrs=TEXT))
    contribution = forms.CharField(label="Мой вклад", max_length=1500, widget=forms.Textarea(attrs=TEXT))
    year = forms.IntegerField(label="Год", min_value=1000, max_value=9999, required=False, widget=forms.NumberInput(attrs=TEXT))
    about = forms.CharField(label="О проекте", required=False, widget=forms.Textarea(attrs=TEXT))
    team = forms.CharField(label="Команда проекта", required=False, max_length=500,
                           help_text="Укажите никнеймы участников через запятую.", widget=forms.TextInput(attrs=TEXT))
    permission = forms.BooleanField(label="У меня есть разрешение на публикацию этих материалов.")

    def clean_team(self):
        names = {name.strip().lstrip("@") for name in self.cleaned_data["team"].split(",") if name.strip()}
        users = list(User.objects.filter(is_active=True, nickname__in=names))
        if len(users) != len(names):
            raise forms.ValidationError("Проверьте никнеймы участников.")
        return users

    def clean(self):
        data = super().clean()
        total = self.initial.get("photo_count", 0) + len(data.get("photos") or []) + bool(data.get("cover"))
        if not 1 <= total <= 4:
            raise forms.ValidationError("Выберите от 1 до 4 фотографий вместе с обложкой.")
        return data


class ProfileForm(forms.Form):
    first_name = forms.CharField(label="Имя", max_length=80, required=False)
    last_name = forms.CharField(label="Фамилия", max_length=80, required=False)
    nick = forms.RegexField(label="Имя пользователя", regex=r"^[A-Za-z0-9_.-]+$", min_length=3, max_length=50)
    city = forms.CharField(label="Город", max_length=100, required=False)
    specialties = forms.MultipleChoiceField(
        required=False, widget=forms.CheckboxSelectMultiple,
        choices=lambda: [(c.name, c.name) for c in CreatorCategory.objects.all()],
    )
    company = forms.CharField(label="Компания / проект", max_length=120, required=False)
    mode = forms.ChoiceField(choices=User.AccountType.choices, widget=forms.HiddenInput)
    customer_bio = forms.CharField(label="О себе", max_length=500, required=False, widget=forms.Textarea)
    creator_bio = forms.CharField(label="О себе", max_length=500, required=False, widget=forms.Textarea)
    avatar = Avatar(required=False)
    remove_avatar = forms.BooleanField(required=False)


class ServiceForm(forms.Form):
    title = forms.CharField(label="Название услуги", max_length=100, widget=forms.TextInput(attrs=TEXT))
    description = forms.CharField(label="Описание", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))
    price = forms.DecimalField(label="Стоимость, ₽", min_value=0, max_digits=10, decimal_places=2,
                               widget=forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}))
