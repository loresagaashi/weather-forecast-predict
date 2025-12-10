import requests
import pandas as pd

url = "https://archive-api.open-meteo.com/v1/archive?latitude=42.6&longitude=20.9&start_date=2024-09-01&end_date=2024-12-01&hourly=temperature_2m,relative_humidity_2m,precipitation"

# Download JSON
r = requests.get(url)
data = r.json()

# Extract hourly values
df = pd.DataFrame({
    "time": data["hourly"]["time"],
    "temperature": data["hourly"]["temperature_2m"],
    "humidity": data["hourly"]["relative_humidity_2m"],
    "precipitation": data["hourly"]["precipitation"]
})

# Save to CSV
df.to_csv("kosovo_weather.csv", index=False)

print("CSV saved as kosovo_weather.csv")
