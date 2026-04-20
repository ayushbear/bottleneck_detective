import os
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Behavioral Bottleneck Detective")

def init_db():
    conn = sqlite3.connect('behavior.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date DATE UNIQUE,
            habit_name TEXT,
            completed BOOLEAN,
            sleep_hours FLOAT,
            stress_level INTEGER,
            work_load TEXT,
            user_excuse TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

class DailyLog(BaseModel):
    log_date: str = "2026-04-16" 
    habit_name: str
    completed: bool
    sleep_hours: float = Field(..., ge=0, le=24)
    stress_level: int = Field(..., ge=1, le=10)
    work_load: str 
    user_excuse: str

@app.post("/log")
async def create_log(log: DailyLog):
    try:
        conn = sqlite3.connect('behavior.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO daily_logs (log_date, habit_name, completed, sleep_hours, stress_level, work_load, user_excuse)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (log.log_date, log.habit_name, log.completed, log.sleep_hours, log.stress_level, log.work_load, log.user_excuse))
        conn.commit()
        return {"status": "success", "message": f"Log for {log.log_date} saved"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Log for this date already exists.")
    finally:
        conn.close()