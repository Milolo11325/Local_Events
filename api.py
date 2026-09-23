import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

load_dotenv()
DB_NAME = os.getenv("DB_NAME", "events.db")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def powitanie():
    return {"messsge": "Witam"}

@app.get("/api/events")
def get_events():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, date, venue FROM events")

    lines = cursor.fetchall()

    conn.close()

    event_list = []
    for line in lines:
        singular_event = {
            "id": line[0],
            "title": line[1],
            "date": line[2],
            "venue": line[3]
        }
        event_list.append(singular_event)

    return event_list