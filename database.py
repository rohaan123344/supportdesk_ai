
import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
DATABASE_PATH = DATA_DIR / "supportdesk.db"


def get_connection():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            order_date TEXT NOT NULL,
            delivery_status TEXT NOT NULL,
            FOREIGN KEY (customer_id)
            REFERENCES customers(customer_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            order_id INTEGER,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            priority TEXT NOT NULL DEFAULT 'Normal',
            FOREIGN KEY (customer_id)
            REFERENCES customers(customer_id),
            FOREIGN KEY (order_id)
            REFERENCES orders(order_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_email TEXT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            details TEXT,
            outcome TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_orders_customer
        ON orders(customer_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_customer
        ON tickets(customer_id)
    """)

    connection.commit()
    connection.close()


def log_activity(action, details, outcome="Success"):

    connection = get_connection()

    connection.execute("""
        INSERT INTO activity_logs (action, details, outcome)
        VALUES (?, ?, ?)
    """, (action, details, outcome))

    connection.commit()
    connection.close()


def save_message(email, role, content):

    connection = get_connection()

    connection.execute("""
        INSERT INTO messages (customer_email, role, content)
        VALUES (?, ?, ?)
    """, (email, role, content))

    connection.commit()
    connection.close()


def get_counts():

    connection = get_connection()
    cursor = connection.cursor()

    result = {}

    for table in ["customers", "orders", "tickets"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        result[table] = cursor.fetchone()[0]

    connection.close()

    return result


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")

    print(get_counts())
