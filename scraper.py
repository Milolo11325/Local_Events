import requests
import sqlite3
from bs4 import BeautifulSoup

conn = sqlite3.connect("events.db")
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        date TEXT,
        venue TEXT
    )
''')

url = "https://www.b90.pl/music_event/"

headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, headers=headers)

html_content = response.text

parsed_html = BeautifulSoup(html_content, "html.parser")

events = parsed_html.find_all("li", class_="event")

for event in events:
    event_name = event.select_one("h4 a.event__title")
    event_date_day = event.select_one("span.event__date h3.event__date_day")
    event_date_year = event.select_one("span.event__date span.event__date_year")

    if event_name:
        title = event_name.text.strip()
    else:
        title = "Brak tytułu"

    date = 1
    if event_date_day:
        date_day = event_date_day.text.strip()
    else:
        date = 0

    if event_date_year:
        date_year = event_date_year.text.strip()
    else:
        date = 0

    if date:
        date = date_day + date_year
    else:
        date = "Brak daty"

    cursor.execute("INSERT INTO events (title, date, venue) VALUES (?, ?, ?)", (title, date, "B90"))

conn.commit()
conn.close()
print("Data has been saved.")