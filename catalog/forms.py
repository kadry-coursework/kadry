from django import forms
from django.utils import timezone

from accounts.models import User

from .uploads import Avatar, Photo, Photos
from .models import CreatorCategory


TEXT = {"class": "field form-control"}


class WorkForm(forms.Form):
    cover = Photo(label="Главное фото", required=False)
    genre = forms.CharField(label="Тип проекта", max_length=80, required=False, widget=forms.TextInput(attrs=TEXT))
    title = forms.CharField(label="Название", max_length=100, widget=forms.TextInput(attrs=TEXT))
    photos = Photos(label="Добавить дополнительные фото", required=False)
    remove_cover = forms.BooleanField(label="Удалить главное фото", required=False)
    role = forms.ChoiceField(
        label="Моя роль",
        widget=forms.Select(attrs={"class": "field form-select"}),
        error_messages={"invalid_choice": "Выберите специальность, активную в вашем профиле."},
    )
    contribution = forms.CharField(label="Мой вклад", max_length=1500, widget=forms.Textarea(attrs=TEXT))
    year = forms.IntegerField(label="Год", min_value=1000, max_value=9999, required=False, widget=forms.NumberInput(attrs=TEXT))
    about = forms.CharField(label="О проекте", required=False, widget=forms.Textarea(attrs=TEXT))
    team = forms.CharField(label="Команда проекта", required=False, max_length=500,
                           widget=forms.HiddenInput())
    permission = forms.BooleanField(label="У меня есть разрешение на публикацию этих материалов.")

    def __init__(self, *args, work=None, active_roles=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.work = work
        self.has_active_roles = bool(active_roles)
        self.fields["role"].choices = [("", "Выберите роль"), *((name, name) for name in active_roles)]
        if work and work.role and work.role not in active_roles:
            self.fields["role"].help_text = "Сохранённая роль больше не активна. Выберите роль заново."
            self.initial["role"] = ""
        elif not work and len(active_roles) == 1:
            self.initial["role"] = active_roles[0]
        self.saved_photos = list(work.photos.all()) if work else []
        self.fields["photos"].max_photos = 3
        self.photo_controls = []
        for photo in self.saved_photos:
            replacement = f"replace_photo_{photo.pk}"
            removal = f"remove_photo_{photo.pk}"
            self.fields[replacement] = Photo(label="Заменить фото", required=False)
            self.fields[removal] = forms.BooleanField(label="Удалить фото", required=False)
            self.photo_controls.append((photo, self[replacement], self[removal]))
        self.fields["year"].initial = timezone.localdate().year
        self.fields["genre"].widget.attrs["placeholder"] = "Например, Fashion editorial"
        self.fields["about"].widget.attrs["placeholder"] = "Расскажите о замысле и результате съёмки"

    def clean_team(self):
        names = {name.strip().lstrip("@") for name in self.cleaned_data["team"].split(",") if name.strip()}
        users = list(User.objects.filter(is_active=True, is_blocked=False, nickname__in=names))
        if len(users) != len(names):
            raise forms.ValidationError("Проверьте никнеймы участников.")
        return users

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        had_cover = bool(self.work and self.work.cover)
        cover = data["cover"]
        if cover and data["remove_cover"]:
            self.add_error("cover", "Выберите замену или удаление главного фото.")
        for photo, replacement, removal in self.photo_controls:
            if data[replacement.name] and data[removal.name]:
                self.add_error(replacement.name, "Выберите замену или удаление фото.")
        kept = sum(not data[removal.name] for _, _, removal in self.photo_controls)
        total = kept + len(data["photos"]) + bool(cover or (had_cover and not data["remove_cover"]))
        if total == 0:
            raise forms.ValidationError("Оставьте хотя бы одно фото.")
        if total not in (1, 3):
            self.add_error("photos", "Оставьте одну обложку или обложку и два дополнительных фото.")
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
