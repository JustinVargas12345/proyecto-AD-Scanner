from ldap3 import Server, Connection, ALL
import socket

def obtener_equipos_ad():
    equipos = []
    try:
        
        ldap_server = "ldap://localhost"        
        dominio = "lab.local"
        usuario = "LAB\\Administrador"         
        password = "Laboratorio1"          

        
        server = Server(ldap_server, get_info=ALL)
        conn = Connection(server, user=usuario, password=password, auto_bind=True)

        
        base_dn = "DC=lab,DC=local"

        
        conn.search(base_dn, '(objectClass=computer)',
                    attributes=['name', 'dNSHostName', 'operatingSystem'])

      
        for entry in conn.entries:
            nombre = str(entry.name)
            so = str(entry.operatingSystem) if 'operatingSystem' in entry else "N/A"
            try:
                ip = socket.gethostbyname(nombre)
            except:
                ip = "N/A"
            equipos.append({
                "nombre": nombre,
                "ip": ip,
                "sistema_operativo": so
            })

    except Exception as e:
        print("Error al conectar con AD:", e)

    return equipos