import pyodbc
import sqlite3
import os


DB_NAME = "local_backup.db"

def get_connection_sqlserver():
    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=DC\SQLEXPRESS;"
            "DATABASE=MonitorRed;"
            "Trusted_Conection=yes;"
        )
        print("[INFO] Conectado a SQL Server")
        return conn
    except Exception as e:
        print("[WARM] No se pudo conectar a SQL Server:", e)
        return None
    
    
def get_connection_sqlite():
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
                       CREATE TABLE ServidoresInfo(
                           Id INTEGER PRIMARY KEY AUTOINCREMENT,
                           Nombre TEXT,
                           IP TEXT,
                           SistemaOperativo TEXT,
                           EstadoPing TEXT,
                           UltimaActualizacion TEXT
                       )
                       
                       """)
    else:
        return sqlite3.connect(DB_NAME)
    
    
    
def get_active_connection():
    conn_sql = get_connection_sqlserver()
    if conn_sql:
        return conn_sql, "SQL Server"
    else:
        return get_connection_sqlite(), "SQLite"
    
    
    
        
