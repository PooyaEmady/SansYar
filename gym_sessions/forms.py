from django import forms

from .validators import validate_session_time_range


class SessionDetailsForm(forms.Form):

    date = forms.DateField()

    start_time = forms.TimeField()

    end_time = forms.TimeField()

    capacity = forms.IntegerField(min_value=1)

    price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0
    )

    def clean(self):
        cleaned_data = super().clean()

        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time is not None and end_time is not None:
            validate_session_time_range(start_time, end_time)

        return cleaned_data