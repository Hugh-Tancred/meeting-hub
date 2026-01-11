import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "meeting_hub.db"

def init_db():
    """Initialize the SQLite database with necessary tables."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Bookings table
    c.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            date TEXT PRIMARY KEY,
            presenter_name TEXT,
            topic TEXT,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Settings table for admin alerts
    c.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def get_booking(date_str):
    """Retrieve a booking for a specific date."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT presenter_name, topic, summary FROM bookings WHERE date = ?", (date_str,))
    result = c.fetchone()
    conn.close()
    return result

def add_booking(date_str, name, topic, summary):
    """Create or update a booking."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT OR REPLACE INTO bookings (date, presenter_name, topic, summary)
        VALUES (?, ?, ?, ?)
    ''', (date_str, name, topic, summary))
    conn.commit()
    conn.close()

def delete_booking(date_str):
    """Delete a booking."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM bookings WHERE date = ?", (date_str,))
    conn.commit()
    conn.close()

def get_alert_message():
    """Get the current admin alert message."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT value FROM settings WHERE key = 'alert_message'")
    result = c.fetchone()
    conn.close()
    return result[0] if result else ""

def set_alert_message(message):
    """Update the admin alert message."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT OR REPLACE INTO settings (key, value)
        VALUES ('alert_message', ?)
    ''', (message,))
    conn.commit()
    conn.close()

def get_all_future_bookings():
    """Get all bookings for future dates."""
    conn = sqlite3.connect(DB_NAME)
    # Using simple string comparison for date filtering as format YYYY-MM-DD allows it
    today = datetime.now().strftime("%Y-%m-%d")
    query = "SELECT date, presenter_name, topic, summary FROM bookings WHERE date >= ? ORDER BY date ASC"
    df = pd.read_sql_query(query, conn, params=(today,))
    conn.close()
    return df
