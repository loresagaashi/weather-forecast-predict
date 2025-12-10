from django import forms


class TemperatureForm(forms.Form):
    temperature = forms.FloatField(
        label="Current temperature (°C)",
        min_value=-80,
        max_value=60,
        help_text="Enter the current air temperature in degrees Celsius.",
    )


