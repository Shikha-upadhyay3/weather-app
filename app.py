from flask import Flask, render_template, request
import requests
import sqlite3
from datetime import datetime
import os
from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY") 

# === Weather Fetching Function ===
def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        print(data)
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return round(temp, 2), desc
    return None, None

# === Search Logging in DB ===
def log_search(city):
    conn = sqlite3.connect('weather.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT,
        date TEXT
    )''')
    today = datetime.now().strftime('%Y-%m-%d')
    c.execute("INSERT INTO logs (city, date) VALUES (?, ?)", (city, today))
    conn.commit()
    conn.close()

# === Home Route ===
@app.route('/', methods=['GET', 'POST'])
def home():
    weather = None
    if request.method == 'POST':
        city = request.form['city']
        temp, desc = get_weather(city)
        if temp is not None:
            weather = {
                "city": city.title(),
                "temp": temp,
                "desc": desc
            }
            log_search(city)
    return render_template("index.html", weather=weather)

# === Stats Route ===
@app.route("/stats")
def stats():
    conn = sqlite3.connect('weather.db')
    c = conn.cursor()
    c.execute("SELECT date, COUNT(*) FROM logs GROUP BY date")
    data = c.fetchall()
    conn.close()

    labels = [row[0] for row in data]
    counts = [row[1] for row in data]

    return render_template("stats.html", labels=labels, counts=counts)

# === Start Flask App ===
if __name__ == '__main__':
    app.run(debug=True)
