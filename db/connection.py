import pyodbc
from config import DB_CONFIG

def connect_sql_server():
    try:
        conn = pyodbc.connect(
            f"DRIVER={DB_CONFIG['driver']};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
        )
        print(" DB Connected")
        return conn
    except Exception as e:
        print(" DB Connection Error:", e)
        return None

conn = connect_sql_server()