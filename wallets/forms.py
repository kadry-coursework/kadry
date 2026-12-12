from django import forms


class TopUpForm(forms.Form):
    top_up_key = forms.UUIDField(widget=forms.HiddenInput)
    top_up_amount = forms.IntegerField(
        label="Сумма демопополнения, ₽",
        min_value=1,
        max_value=9_999_999_999,
        widget=forms.NumberInput(attrs={"class": "field form-control", "step": "1"}),
    )
