from django import forms

from .models import CreatorProfile, Service


TEXT = {"class": "field form-control"}


class CreatorProfileForm(forms.ModelForm):
    class Meta:
        model = CreatorProfile
        fields = ("category", "city", "description")
        widgets = {
            "category": forms.Select(attrs={"class": "field form-select"}),
            "city": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 5}),
        }


class ServiceForm(forms.ModelForm):
    min_hourly_rate = forms.IntegerField(
        label="Ставка от, ₽/ч",
        min_value=0,
        max_value=99_999_999,
        widget=forms.NumberInput(attrs={**TEXT, "step": "1"}),
    )
    max_hourly_rate = forms.IntegerField(
        label="Ставка до, ₽/ч",
        min_value=0,
        max_value=99_999_999,
        widget=forms.NumberInput(attrs={**TEXT, "step": "1"}),
    )

    class Meta:
        model = Service
        fields = ("title", "description", "min_hourly_rate", "max_hourly_rate", "is_active")
        labels = {"title": "Название услуги", "is_active": "Активна"}
        widgets = {
            "title": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 5}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input", "role": "switch"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            for field in ("min_hourly_rate", "max_hourly_rate"):
                self.initial[field] = int(getattr(self.instance, field))

    def clean(self):
        data = super().clean()
        if self.instance.pk:
            for field in ("min_hourly_rate", "max_hourly_rate"):
                if field in data and field not in self.changed_data:
                    data[field] = getattr(self.instance, field)
        minimum = data.get("min_hourly_rate")
        maximum = data.get("max_hourly_rate")
        if minimum is not None and maximum is not None and minimum > maximum:
            self.add_error("max_hourly_rate", "Максимальная ставка должна быть не ниже минимальной.")
        return data
