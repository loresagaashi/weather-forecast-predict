from datetime import date
from typing import Any, Dict, List

from django.shortcuts import render

from weather_model import (
    DATA_FILE,
    TemperatureRainModel,
    forecast_until_friday,
    load_dataset,
    train_temperature_threshold_model,
)

from .forms import TemperatureForm


def _train_model() -> TemperatureRainModel:
    """Train the temperature-based model on the Kosovo weather dataset."""
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset file '{DATA_FILE}' not found. "
            "Generate it first by running convert.py."
        )

    data = load_dataset(DATA_FILE)
    if not data:
        raise ValueError("Loaded dataset is empty; cannot train model.")

    return train_temperature_threshold_model(data)


def index(request) -> Any:
    context: Dict[str, Any] = {"form": TemperatureForm()}

    if request.method == "POST":
        form = TemperatureForm(request.POST)
        context["form"] = form

        if form.is_valid():
            temp_c = form.cleaned_data["temperature"]
            try:
                model = _train_model()
            except Exception as exc:  # noqa: BLE001
                context["error"] = str(exc)
            else:
                today = date.today()
                will_rain_today = model.predict(temp_c)
                forecast_dict = forecast_until_friday(model, temp_c, today=today)

                forecast_list: List[Dict[str, Any]] = []
                for d, rain_flag in sorted(forecast_dict.items(), key=lambda kv: kv[0]):
                    forecast_list.append(
                        {
                            "date": d,
                            "rain": rain_flag,
                            "label": "RAIN" if rain_flag else "NO RAIN",
                        }
                    )

                context.update(
                    {
                        "model_trained": True,
                        "accuracy": model.accuracy * 100.0,
                        "threshold": model.threshold,
                        "rain_if_below": model.rain_if_below,
                        "today": today,
                        "input_temp": temp_c,
                        "will_rain_today": will_rain_today,
                        "forecast": forecast_list,
                    }
                )

    return render(request, "weather_app/index.html", context)


