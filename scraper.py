import requests
import sqlite3
import os
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import logging



logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

load_dotenv()
DB_NAME = os.getenv("DB_NAME", "events.db")

months = {
    "styczeń": "01", "stycznia": "01",
    "luty": "02", "lutego": "02",
    "marzec": "03", "marca": "03",
    "kwiecień": "04", "kwietnia": "04",
    "maj": "05", "maja": "05",
    "czerwiec": "06", "czerwca": "06",
    "lipiec": "07", "lipca": "07",
    "sierpień": "08", "sierpnia": "08",
    "wrzesień": "09", "września": "09",
    "październik": "10", "października": "10",
    "listopad": "11", "listopada": "11",
    "grudzień": "12", "grudnia": "12"
}

def clean_old_events():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    query = """
    DELETE FROM events 
    WHERE 
        (date LIKE '%-00' AND substr(date, 1, 7) < strftime('%Y-%m', 'now', 'localtime'))
        OR 
        (date NOT LIKE '%-00' AND date < date('now', 'localtime'))
    """
    cursor.execute(query)
    deleted_rows = cursor.rowcount
    
    conn.commit()
    conn.close()
    
    if deleted_rows > 0:
        logging.info(f"Oczyszczono bazę: usunięto {deleted_rows} przestarzałych wydarzeń.")
    else:
        logging.info("Oczyszczanie bazy: brak przestarzałych wydarzeń do usunięcia.")


def scrape_b90():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            date TEXT,
            venue TEXT,
            UNIQUE(title, date, venue)
        )
    ''')

    url = "https://www.b90.pl/music_event/"

    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, headers=headers)

    html_content = response.text

    parsed_html = BeautifulSoup(html_content, "html.parser")

    events = parsed_html.find_all("li", class_="event")

    for event in events:
        try:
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


            date = date.split('.')
            date = f"{date[2]}-{date[1]}-{date[0]}"

            cursor.execute("INSERT OR IGNORE INTO events (title, date, venue) VALUES (?, ?, ?)", (title, date, "B90"))

        except AttributeError:
            logging.warning("Pominięto uszkodzone wydarzenie (brakujący element HTML).")
            continue 
            
        except Exception as e:
            logging.error(f"Niespodziewany błąd podczas przetwarzania kafelka: {e}")
            continue

    conn.commit()
    conn.close()
    logging.info("B90 - Data has been saved.")


def scrape_100cznia():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            date TEXT,
            venue TEXT,
            UNIQUE(title, date, venue)
        )
    ''')
    url = "https://100cznia.pl/program/"
    
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, headers=headers)

    html_content = response.text

    parsed_html = BeautifulSoup(html_content, "html.parser")

    events = parsed_html.find_all("div", class_="wydarzenia")

    for event in events:
        try:
            event_name = event.select_one("a span.elementor-icon-list-text")
            event_date_day = event.select_one("p.elementor-heading-title")
            event_date_year = event.select_one("li.elementor-icon-list-item span.elementor-icon-list-text")


            if event_name:
                title = event_name.text.strip()
            else:
                title = "Brak tytułu"

            if event_date_year:
                date_year = event_date_year.text.strip().replace(" //", "")

            if event_date_day:
                day = event_date_day.text.strip().zfill(2)
            else:
                day = "00"
            rest_of_date = event_date_year.text.strip().lower()

            month = "00"
            year = "0000"

            for name, n in months.items():
                if name in rest_of_date:
                    month = n
                    break

            if date_year.split()[1]:
                year = date_year.split()[1]

            date = f"{year}-{month}-{day}"

            cursor.execute("INSERT OR IGNORE INTO events (title, date, venue) VALUES (?, ?, ?)", (title, date, "100cznia"))

        except AttributeError:
            logging.warning("Pominięto uszkodzone wydarzenie (brakujący element HTML).")
            continue 
            
        except Exception as e:
            logging.error(f"Niespodziewany błąd podczas przetwarzania kafelka: {e}")
            continue

    conn.commit()
    conn.close()
    logging.info("100cznia - Data has been saved.")





logging.info("Rozpoczynam pobieranie danych...")
clean_old_events()
scrape_b90()
scrape_100cznia()
logging.info("Wszystkie dane zostały pobrane i zapisane!")