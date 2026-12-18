from django import forms

from catalog.uploads import Photo, Photos
from catalog.models import CreatorCategory
from .models import Task


TEXT = {"class": "field form-control"}


class TaskForm(forms.ModelForm):
    references = Photos(label="Референсы")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["references"].max_photos = 2
        self.fields["references"].required = False
        self.photo_controls = []
        if self.instance.pk:
            if self.instance.cover:
                self.add_photo_control("cover", self.instance.cover, None)
            for photo in self.instance.photos.all():
                self.add_photo_control(photo.pk, photo.image, photo)

    def add_photo_control(self, key, image, photo):
        replacement = f"replace_photo_{key}"
        removal = f"remove_photo_{key}"
        self.fields[replacement] = Photo(required=False)
        self.fields[removal] = forms.BooleanField(required=False)
        self.photo_controls.append((image, self[replacement], self[removal], photo))

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        kept = []
        for image, replacement, removal, photo in self.photo_controls:
            if data[removal.name]:
                if data[replacement.name]:
                    self.add_error(replacement.name, "Выберите удаление или замену фотографии.")
            else:
                kept.append((image, data[replacement.name], photo))
        total = len(kept) + len(data["references"])
        if not total:
            self.add_error("references", "Добавьте хотя бы одну фотографию.")
        elif total > 2:
            self.add_error("references", "Можно добавить до 2 фотографий.")
        data["kept_photos"] = kept
        return data

    date = forms.DateField(
        label="Дата съёмки",
        widget=forms.DateInput(format="%Y-%m-%d", attrs={**TEXT, "type": "date"}),
    )
    requirements = forms.CharField(label="Условия и ожидаемый результат", widget=forms.Textarea(attrs={**TEXT, "rows": 4}))

    class Meta:
        model = Task
        fields = ("title", "description", "city", "requirements", "date")
        widgets = {
            "title": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 5}),
            "city": forms.TextInput(attrs=TEXT),
        }


class PositionForm(forms.Form):
    category = forms.ModelChoiceField(
        label="Специальность", queryset=CreatorCategory.objects.all(),
        empty_label="Выберите", widget=forms.Select(attrs={"class": "field form-select"}),
    )
    count = forms.IntegerField(
        label="Количество участников",
        initial=1,
        min_value=1,
        max_value=20,
        widget=forms.NumberInput(attrs=TEXT),
    )
    budget = forms.DecimalField(
        label="Бюджет на работу, ₽",
        min_value=0,
        max_digits=12, decimal_places=2,
        widget=forms.NumberInput(attrs={**TEXT, "step": "0.01"}),
    )


class BasePositions(forms.BaseFormSet):
    def clean(self):
        if any(self.errors):
            return
        categories = [form.cleaned_data["category"] for form in self.forms if form.cleaned_data]
        if len(set(categories)) != len(categories):
            raise forms.ValidationError("Для одной специальности укажите общее количество участников.")


Positions = forms.formset_factory(PositionForm, formset=BasePositions, extra=0, min_num=1,
                                validate_min=True, max_num=20, validate_max=True, absolute_max=20)


class ApplyForm(forms.Form):
    role = forms.ChoiceField(label="Специальность", choices=[], widget=forms.Select(attrs={"class": "field form-select"}))
    message = forms.CharField(label="Сообщение организатору", widget=forms.Textarea(attrs={**TEXT, "rows": 5}))
    amount = forms.DecimalField(label="Предлагаемая сумма, ₽", min_value=0, max_digits=12, decimal_places=2,
                                widget=forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}))

    def __init__(self, *args, task=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [("", "Выберите позицию"), *[(role[0], role[0]) for role in task["roles"]]] if task else []
