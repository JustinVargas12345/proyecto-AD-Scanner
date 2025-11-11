from ldap3 import Server, Connection,  ALL
from ping3 import ping 
import pandas as pd
import socket
import wmi







DC_SERVER = "localhost"
BASE_DN = "DC=lab,DC=local"
USER = "administrador@lab.local"
PASSWORD = "Laboratorio1"

print("\n🔐 Conectando al Active Directory")
server = Server(DC_SERVER, get_info=ALL)
conn = Connection(server, user=USER, password=PASSWORD, auto_bind=True)
print("✅ Conexion al AD exitosa.\n")


conn.search(BASE_DN, "(objectClass=computer)", attributes=["name","operatingSystem", "dNSHostName"])
equipos = conn.entries
print(f"🧾 {len(equipos)} equipos encontrados en el dominio.\n")


data = []

for eq in equipos:
    nombre = str(eq.name)
    so = str(eq.operatingSystem) if eq.operatingSystem else "Desconocido"
    hostname = str(eq.dNSHostName) if eq.dNSHostName else nombre
    ip = "N/A"
    estado_ping = "Offline"
    cpu = "N/A"
    ram = "N/A"
    disco = "N/A"
    
    print(f"🔎 Procesando {nombre}...")
    
    try:
        ip = socket.gethostbyname(hostname)
        respuesta = ping(ip, timeout=1)
        if respuesta:
            estado_ping = "Online"
    except Exception as e:
        print(f"Ha ocurrido una excepcion en tiempo de ejecucion: {e}")
        #pass
    
    if estado_ping == "Online":
        try:
            c = wmi.WMI(computer=hostname, user=USER, password=PASSWORD)
            
            for sistema in c.Win32_OperatingSystem():
                ram = f"{round(int(sistema.TotalVisibleMemorySize) / (1024*1024), 2)} GB"
                so = sistema.Caption
                disco = "N/A"
                cpu = "N/A"
                
                
            for proc in c.Win32_Processor():
                cpu = proc.Name.strip()
                
                
            for disk in c.Win32_LogicalDisk(DriveTytpe=3):
                if disk.DeviceID == "C:":
                    total_gb = round(int(disk.Size) / (1024**3), 2)
                    free_gb = round(int(disk.FreeSpace) / (1024**3), 2)
                    disco = f"{free_gb}/{total_gb} GB libres"
                    break
                
        except Exception:
            pass
        
        
        
        
data.append({
    
    
         "Nombre": nombre,
        "Host": hostname,
        "Sistema Operativo": so,
        "IP": ip,
        "Ping": estado_ping,
        "CPU": cpu,
        "RAM": ram,
        "Disco": disco
})
        
df = pd.DataFrame(data)
print("\n📋 Resultados del escaneo:\n")
print(df)
df.to_csv("reporte_lab_v2.csv", index=False, encoding="utf-8-sig")

print("\n✅ Escaneo completado. Archivo generado: 'reporte_lab_v2.csv'")