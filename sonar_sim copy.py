# -*- coding: utf-8 -*-
"""
Simulador de Sonar Interactivo
Requiere:
    pip install PySide6 matplotlib numpy
"""

import sys
import random
import numpy as np
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView, QGridLayout
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# --- Simulación de datos ---
def generate_data(data_points=360, num_contacts=5):
    data = np.random.uniform(5, 10, size=data_points)
    angles = np.linspace(0, 360, data_points)

    for _ in range(num_contacts):
        center = random.randint(0, data_points - 1)
        width = random.randint(3, 10)
        strength = random.uniform(40, 99)
        for j in range(-width // 2, width // 2 + 1):
            idx = (center + j) % data_points
            falloff = 1.0 - (j * j) / (width * width)
            data[idx] = strength * falloff
    return data, angles


# --- Análisis de datos ---
def analyze(data, angles, noise_threshold, min_contact_size, distance_factor):
    filtered = np.copy(data)
    for i in range(1, len(data) - 1):
        filtered[i] = (data[i - 1] + data[i] + data[i + 1]) / 3.0

    contacts = []
    i = 0
    while i < len(filtered):
        if filtered[i] > noise_threshold:
            start = i
            while i < len(filtered) and filtered[i] > noise_threshold:
                i += 1
            end = i - 1
            width = end - start + 1

            if width >= min_contact_size:
                segment = filtered[start:end + 1]
                peak_strength = np.max(segment)
                peak_idx = np.argmax(segment) + start
                bearing = angles[peak_idx]
                distance = (100 - peak_strength) * distance_factor
                confidence = peak_strength / 100.0

                if peak_strength > 80:
                    type_ = "Rock/Structure"
                elif width > 10:
                    type_ = "Vessel"
                elif peak_strength < 40 and width < 5:
                    type_ = "Marine Life"
                else:
                    type_ = "Unknown"

                contacts.append({
                    "distance": distance,
                    "bearing": bearing,
                    "size": width * 2.0,
                    "confidence": confidence,
                    "type": type_,
                    "peak": peak_strength
                })
        else:
            i += 1
    return contacts, filtered


# --- Interfaz principal ---
class SonarSimulator(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Sonar Interactivo")
        self.resize(1200, 700)

        # Layout principal
        main_layout = QVBoxLayout(self)

        # Panel superior: parámetros
        param_layout = QGridLayout()
        self.inputs = {}

        labels = [
            ("Noise Threshold", "10"),
            ("Min Contact Size", "0.2"),
            ("Distance Factor", "1500"),
            ("Data Points", "360"),
            ("Number of Contacts", "5")
        ]

        for i, (label, default) in enumerate(labels):
            lbl = QLabel(label)
            inp = QLineEdit(default)
            inp.setFixedWidth(100)
            self.inputs[label] = inp
            param_layout.addWidget(lbl, 0, i)
            param_layout.addWidget(inp, 1, i)

        self.run_button = QPushButton("Ejecutar simulación")
        self.run_button.clicked.connect(self.run_simulation)
        param_layout.addWidget(self.run_button, 1, len(labels))

        main_layout.addLayout(param_layout)

        # Panel inferior: 2 columnas
        bottom_layout = QHBoxLayout()

        # Tabla de contactos
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Distancia (m)", "Rumbo (°)", "Tamaño (m)", "Tipo", "Confianza"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        bottom_layout.addWidget(self.table, 40)

        # Gráfica
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        bottom_layout.addWidget(self.canvas, 60)

        main_layout.addLayout(bottom_layout)

        # Ejecutar una vez al inicio
        self.run_simulation()

    def run_simulation(self):
        # Leer parámetros
        noise_threshold = float(self.inputs["Noise Threshold"].text())
        min_contact_size = float(self.inputs["Min Contact Size"].text())
        distance_factor = float(self.inputs["Distance Factor"].text())
        data_points = int(self.inputs["Data Points"].text())
        num_contacts = int(self.inputs["Number of Contacts"].text())

        # Generar y analizar datos
        data, angles = generate_data(data_points, num_contacts)
        contacts, filtered = analyze(data, angles, noise_threshold, min_contact_size, distance_factor)

        # Actualizar tabla
        self.table.setRowCount(len(contacts))
        for row, c in enumerate(contacts):
            self.table.setItem(row, 0, QTableWidgetItem(f"{c['distance']:.1f}"))
            self.table.setItem(row, 1, QTableWidgetItem(f"{c['bearing']:.1f}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{c['size']:.1f}"))
            self.table.setItem(row, 3, QTableWidgetItem(c['type']))
            self.table.setItem(row, 4, QTableWidgetItem(f"{c['confidence']*100:.1f}%"))

        # Dibujar gráfica
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(angles, data, label="Raw Signal", color="gray", alpha=0.5)
        ax.plot(angles, filtered, label="Filtered Signal", color="blue")

        for c in contacts:
            ax.axvline(c["bearing"], color="red", linestyle="--", alpha=0.6)
            ax.text(c["bearing"], c["peak"] + 3, f"{c['type']} ({int(c['confidence']*100)}%)",
                    rotation=90, color="red", fontsize=8, ha='center')

        ax.set_title("Simulación de Sonar — Detección de Contactos")
        ax.set_xlabel("Ángulo de escaneo (°)")
        ax.set_ylabel("Intensidad de señal")
        ax.legend()
        ax.grid(True)

        self.canvas.draw()


# --- Ejecutar aplicación ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SonarSimulator()
    window.show()
    sys.exit(app.exec())
