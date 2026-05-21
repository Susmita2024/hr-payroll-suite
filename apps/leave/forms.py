from django import forms

from .models import LeaveType


class LeaveRequestForm(forms.Form):
    leave_type = forms.ModelChoiceField(
        queryset=LeaveType.objects.all(),
        empty_label="Select leave type",
        widget=forms.Select(attrs={'class': 'form-field__input'}),
    )
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-field__input'}),
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-field__input'}),
    )
    reason = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'class': 'form-field__input',
            'placeholder': 'Briefly describe the reason for your leave (optional)',
        }),
    )

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        if start_date and end_date and end_date <= start_date:
            raise forms.ValidationError("End date must be after start date.")
        return cleaned_data
