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
    class Meta:
        model = Service
        fields = ("title", "description", "min_hourly_rate", "max_hourly_rate", "terms", "is_active")
        widgets = {
            "title": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 4}),
            "min_hourly_rate": forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}),
            "max_hourly_rate": forms.NumberInput(attrs={**TEXT, "min": "0", "step": "0.01"}),
            "terms": forms.Textarea(attrs={**TEXT, "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean(self):
        data = super().clean()
        minimum = data.get("min_hourly_rate")
        maximum = data.get("max_hourly_rate")
        if minimum is not None and maximum is not None and minimum > maximum:
            self.add_error("max_hourly_rate", "Максимальная ставка должна быть не ниже минимальной.")
        return data
