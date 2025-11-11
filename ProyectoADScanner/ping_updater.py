import threading
import time
from ping3 import ping
from datetime import datetime
from db_manager import get_active_connection


def actualizar_estado_ping(equipos, callback_actualizacion):
    conn, motor = get_active_connection()
    print(f"[INFO] Motor activo: {motor}")
    
    
    while True:
        for eq in equipos:
            estado = "Online" if ping(eq['ip'], timeout=2) else "Offline"
            eq['estado_ping'] = estado
            eq['ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            callback_actualizacion(eq['nombre'], estado)
            guardar_datos(eq, conn, motor)
        time.sleep(60)
        
        
def guardar_datos(eq, conn, motor):
    try:
        cursor = conn.cursor()
        if motor == "SQL Server":
            cursor.excecute(""" 
                            IF NOT EXISTS (SELECT 1 FROM ServidoresInfo WHERE Nombre = ?)
                                INSERT INTO ServidoresInfo (Nombre, IP, SistemaOperativo, EstadoPing, UltimaActualizacion)
                                VALUES (?,?,?,?, GETDATE())
                            ELSE 
                                UPDATE ServidoresInfo
                                SET EstadoPing = ?, UltimaActualizacion = GETDATE()
                                WHERE Nombre = ?
                            """, eq['nombre'], eq['nombre'],eq['ip'], 'N/A', eq['estado_ping'], eq['estado_ping'], eq['nombre'])
        else:  # SQLite
            cursor.execute("""
                INSERT OR REPLACE INTO ServidoresInfo (Id, Nombre, IP, SistemaOperativo, EstadoPing, UltimaActualizacion)
                VALUES ((SELECT Id FROM ServidoresInfo WHERE Nombre = ?), ?, ?, ?, ?, ?)
            """, (eq['nombre'], eq['nombre'], eq['ip'], 'N/A', eq['estado_ping'], eq['ultima_actualizacion']))
        conn.commit()
    except Exception as e:
        print("[ERROR] Error al guardar datos:", e)