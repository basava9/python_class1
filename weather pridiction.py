
from flask import Flask, render_template, request
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("API_KEY")

@app.route("/", methods=["GET", "POST"])
def home():

    weather = None
    error = None

    if request.method == "POST":

        city = request.form.get("city", "").strip()

        if not city:
            error = "Please enter a city name."

        elif not API_KEY:
            error = "API key is missing. Please configure your .env file."

        else:
            url = "https://api.openweathermap.org/data/2.5/weather"

            params = {
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }

            try:
                response = requests.get(
                    url, params=params, timeout=10
                )

                data = response.json()

                if response.status_code == 200:

                    weather = {
                        "city": data["name"],
                        "country": data["sys"]["country"],
                        "temperature": data["main"]["temp"],
                        "feels_like": data["main"]["feels_like"],
                        "humidity": data["main"]["humidity"],
                        "wind": data["wind"]["speed"],
                        "description": data["weather"][0]["description"],
                        "icon": data["weather"][0]["icon"]
                    }

                elif response.status_code == 404:
                    error = "City not found. Please try again."

                elif response.status_code == 401:
                    error = "Invalid API key or API access not activated."

                else:
                    error = "Unable to fetch weather information."

            except requests.exceptions.Timeout:
                error = "Weather service timed out. Try again."

            except requests.exceptions.RequestException:
                error = "Network error. Check your internet connection."

    return render_template(
        "index.html",
        weather=weather,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
