from flask import Flask, render_template, request
import requests

app = Flask(__name__)

CITIES = [
    "Adana","Adıyaman","Afyonkarahisar","Ağrı","Amasya","Ankara","Antalya","Artvin",
    "Aydın","Balıkesir","Bilecik","Bingöl","Bitlis","Bolu","Burdur","Bursa",
    "Çanakkale","Çankırı","Çorum","Denizli","Diyarbakır","Edirne","Elazığ","Erzincan",
    "Erzurum","Eskişehir","Gaziantep","Giresun","Gümüşhane","Hakkari","Hatay","Isparta",
    "Mersin","İstanbul","İzmir","Kars","Kastamonu","Kayseri","Kırklareli","Kırşehir",
    "Kocaeli","Konya","Kütahya","Malatya","Manisa","Kahramanmaraş","Mardin","Muğla",
    "Muş","Nevşehir","Niğde","Ordu","Rize","Sakarya","Samsun","Siirt","Sinop","Sivas",
    "Tekirdağ","Tokat","Trabzon","Tunceli","Şanlıurfa","Uşak","Van","Yozgat","Zonguldak",
    "Aksaray","Bayburt","Karaman","Kırıkkale","Batman","Şırnak","Bartın","Ardahan",
    "Iğdır","Yalova","Karabük","Kilis","Osmaniye","Düzce"
]

WEATHER_CODES = {
    0: ("Güneşli", "☀️", "sunny"),
    1: ("Az Bulutlu", "🌤️", "cloudy"),
    2: ("Parçalı Bulutlu", "⛅", "cloudy"),
    3: ("Kapalı", "☁️", "cloudy"),
    51: ("Çisenti", "🌦️", "rain"),
    61: ("Yağmurlu", "🌧️", "rain"),
    71: ("Karlı", "❄️", "snow"),
    95: ("Fırtına", "⛈️", "storm")
}

def get_weather(city):
    geo = requests.get(
        f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=tr"
    ).json()

    if "results" not in geo:
        return None

    lat = geo["results"][0]["latitude"]
    lon = geo["results"][0]["longitude"]

    data = requests.get(
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&current_weather=true"
        f"&daily=temperature_2m_max,temperature_2m_min,weathercode"
        f"&timezone=auto"
    ).json()

    current = data["current_weather"]
    desc, icon, bg = WEATHER_CODES.get(
        current["weathercode"], ("Bilinmiyor", "❔", "default")
    )

    daily = []
    for i in range(3):
        code = data["daily"]["weathercode"][i]
        d_desc, d_icon, _ = WEATHER_CODES.get(code, ("", "❔", ""))
        daily.append({
            "min": data["daily"]["temperature_2m_min"][i],
            "max": data["daily"]["temperature_2m_max"][i],
            "icon": d_icon,
            "desc": d_desc
        })

    return {
        "city": city,
        "temp": current["temperature"],
        "desc": desc,
        "icon": icon,
        "bg": bg,
        "daily": daily
    }

@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    if request.method == "POST":
        city = request.form.get("city")
        weather = get_weather(city)

    return render_template("index.html", cities=CITIES, weather=weather)

if __name__ == "__main__":
    app.run(debug=True)
