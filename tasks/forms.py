from django import forms

from catalog.models import CreatorCategory
from .models import Task


TEXT = {"class": "field form-control"}


class TaskForm(forms.ModelForm):
    date = forms.DateField(
        label="Дата съёмки",
        widget=forms.DateInput(format="%Y-%m-%d", attrs={**TEXT, "type": "date"}),
    )
    requirements = forms.CharField(label="Условия и ожидаемый результат", widget=forms.Textarea(attrs={**TEXT, "rows": 4}))

    class Meta:
        model = Task
        fields = ("title", "description", "city", "requirements", "reference", "date")
        widgets = {
            "title": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 5}),
            "city": forms.TextInput(attrs=TEXT),
            "reference": forms.URLInput(attrs=TEXT),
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
