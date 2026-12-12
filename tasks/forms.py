from django import forms

from .models import Task


TEXT = {"class": "field form-control"}


class TaskForm(forms.ModelForm):
    date = forms.DateField(
        label="Дата съёмки",
        widget=forms.DateInput(format="%Y-%m-%d", attrs={**TEXT, "type": "date"}),
    )
    count = forms.IntegerField(
        label="Количество участников",
        initial=1,
        min_value=1,
        max_value=20,
        widget=forms.NumberInput(attrs=TEXT),
    )
    budget = forms.IntegerField(
        label="Бюджет на работу, ₽",
        min_value=0,
        max_value=9_999_999_999,
        widget=forms.NumberInput(attrs={**TEXT, "step": "1"}),
    )

    class Meta:
        model = Task
        fields = (
            "title", "description", "city", "requirements", "reference",
            "category", "count", "date", "budget",
        )
        widgets = {
            "title": forms.TextInput(attrs=TEXT),
            "description": forms.Textarea(attrs={**TEXT, "rows": 5}),
            "city": forms.TextInput(attrs=TEXT),
            "requirements": forms.Textarea(attrs={**TEXT, "rows": 4}),
            "reference": forms.URLInput(attrs=TEXT),
            "category": forms.Select(attrs={"class": "field form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Выберите"

class PublicationForm(forms.Form):
    publication_key = forms.UUIDField(widget=forms.HiddenInput)


class ApplyForm(forms.Form):
    role = forms.CharField(label="Специальность", disabled=True, widget=forms.TextInput(attrs=TEXT))
    message = forms.CharField(
        label="Сообщение организатору",
        widget=forms.Textarea(attrs={**TEXT, "rows": 5}),
    )
    amount = forms.IntegerField(
        label="Предлагаемая сумма, ₽",
        min_value=0,
        max_value=9_999_999_999,
        widget=forms.NumberInput(attrs={**TEXT, "step": "1"}),
    )

    def __init__(self, *args, task, **kwargs):
        super().__init__(*args, **kwargs)
        self.task = task
        self.initial["role"] = task.category.name

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if not self.task.budget_min <= amount <= self.task.budget_max:
            raise forms.ValidationError("Укажите сумму в пределах бюджета задания.")
        return amount


class ApplicationConfirmationForm(forms.Form):
    review_key = forms.UUIDField(widget=forms.HiddenInput)
