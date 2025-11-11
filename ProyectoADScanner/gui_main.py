import sys
import threading
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLabel 
from ad_scanner import obtener_equipos_ad
from ping_updater import actualizar_estado_ping
from PyQt5.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self, parent = ..., flags = ...):
        super().__init__()
        self.setWindowTitle("Monitor de Servidores - Active Directory")
        self.setGeometry(200,100,800,450)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Nombre", "IP", "Sistema Operativo", "Estado Ping"])

        self.status_label = QLabel("Estado: Cargando equipos del AD...")
        layout = QVBoxLayout()
        layout.addWidget(self.table)
        layout.addWidget(self.status_label)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.equipos = obtener_equipos_ad("lab.local", "Administrador", "Laboratorio1")
        self.cargar_tabla()

        self.status_label.setText(f"{len(self.equipos)} equipos detectados. Escaneando pings...")

        hilo_ping = threading.Thread(target=actualizar_estado_ping, args=(self.equipos, self.actualizar_tabla), daemon=True)
        hilo_ping.start()

    def cargar_tabla(self):
        self.table.setRowCount(len(self.equipos))
        for i, eq in enumerate(self.equipos):
            self.table.setItem(i, 0, QTableWidgetItem(eq["nombre"]))
            self.table.setItem(i, 1, QTableWidgetItem(eq["ip"]))
            self.table.setItem(i, 2, QTableWidgetItem("N/A"))
            self.table.setItem(i, 3, QTableWidgetItem("Verificando..."))

    def actualizar_tabla(self, nombre, estado):
        for i in range(self.table.rowCount()):
            if self.table.item(i, 0).text() == nombre:
                item_estado = QTableWidgetItem(estado)
                item_estado.setTextAlignment(Qt.AlignCenter)
                item_estado.setForeground(Qt.green if estado == "Online" else Qt.red)
                self.table.setItem(i, 3, item_estado)
                break