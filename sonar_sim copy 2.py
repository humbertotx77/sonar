# -*- coding: utf-8 -*-
"""
================================================================================
Sonar Detection Simulator (Interactive Radar View)
--------------------------------------------------------------------------------
Author: Jose Humberto Aguilar
Date: November 12, 2025
Version: 1.0
Language: Python 3 (PySide6 + Matplotlib + NumPy)

Description:
    This program simulates a sonar system that scans a 360° field and detects
    objects ("contacts") based on signal intensity. It includes a GUI with:
        • Adjustable simulation parameters (thresholds, scaling, etc.)
        • Real-time graph updates with one click
        • Two visualizations:
            1. Linear signal graph (filtered and raw signal)
            2. Polar radar-like sonar display
        • A data table showing each detected contact with distance, bearing,
          size, type, and confidence.

Requirements:
    pip install PySide6 matplotlib numpy

Notes:
    This simulator emulates the behavior of a C sonar analysis module,
    providing visual and analytical feedback for testing and tuning parameters.
================================================================================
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


# =============================================================================
# DATA GENERATION MODULE
# =============================================================================
def generate_data(data_points=360, num_contacts=5):
    """
    Simulates sonar signal data for testing.

    Parameters:
        data_points (int): Total number of signal samples in one 360° scan.
        num_contacts (int): Number of simulated sonar echoes ("contacts").

    Returns:
        tuple: (signal_data, bearing_angles)
            signal_data: 1D NumPy array of signal intensity values.
            bearing_angles: 1D NumPy array of angles from 0° to 360°.
    """
    # Background noise (random low-level signal)
    data = np.random.uniform(5, 10, size=data_points)
    angles = np.linspace(0, 360, data_points)

    # Inject synthetic contact signatures
    for _ in range(num_contacts):
        center = random.randint(0, data_points - 1)
        width = random.randint(3, 10)
        strength = random.uniform(40, 99)
        for j in range(-width // 2, width // 2 + 1):
            idx = (center + j) % data_points
            falloff = 1.0 - (j * j) / (width * width)
            data[idx] = strength * falloff
    return data, angles


# =============================================================================
# ANALYSIS MODULE
# =============================================================================
def analyze(data, angles, noise_threshold, min_contact_size, distance_factor):
    """
    Processes raw sonar data to identify and classify potential contacts.

    Steps:
        1. Apply a simple 3-point moving average filter.
        2. Identify peaks above the noise threshold.
        3. Estimate contact properties (size, distance, confidence, etc.)
        4. Classify each contact (rock, vessel, marine life, unknown).

    Parameters:
        data (array): Raw signal intensity values.
        angles (array): Bearing angles in degrees.
        noise_threshold (float): Minimum signal level considered valid.
        min_contact_size (float): Minimum width (in samples) for a valid contact.
        distance_factor (float): Scaling factor for estimated distance.

    Returns:
        tuple: (contacts, filtered_data)
            contacts: list of dictionaries containing contact information.
            filtered_data: 1D NumPy array of filtered signal values.
    """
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

                # Simple contact type classification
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


# =============================================================================
# MAIN GUI CLASS
# =============================================================================
class SonarSimulator(QWidget):
    """
    Main GUI window for the sonar simulation.

    Includes:
        - Input fields for parameter adjustment
        - Run Simulation button
        - Contact results table
        - Two graphs:
            1. Linear signal (raw + filtered)
            2. Polar radar-style sonar view
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sonar Detection Simulator")
        self.resize(1500, 800)

        main_layout = QVBoxLayout(self)

        # ---------------------------------------------------------------------
        # Top control panel (parameter inputs)
        # ---------------------------------------------------------------------
        param_layout = QGridLayout()
        self.inputs = {}

        labels = [
            ("Noise Threshold", "10"),
            ("Min Contact Size", "0.2"),
            ("Distance Factor", "1500"),
            ("Data Points", "360"),
            ("# Contacts", "5")
        ]

        for i, (label, default) in enumerate(labels):
            lbl = QLabel(label)
            inp = QLineEdit(default)
            inp.setFixedWidth(100)
            self.inputs[label] = inp
            param_layout.addWidget(lbl, 0, i)
            param_layout.addWidget(inp, 1, i)

        self.run_button = QPushButton("Run Simulation")
        self.run_button.clicked.connect(self.run_simulation)
        param_layout.addWidget(self.run_button, 1, len(labels))

        main_layout.addLayout(param_layout)

        # ---------------------------------------------------------------------
        # Lower layout (results + visualizations)
        # ---------------------------------------------------------------------
        bottom_layout = QHBoxLayout()

        # --- Table for contact data ---
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Distance (m)", "Bearing (°)", "Size (m)", "Type", "Confidence"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        bottom_layout.addWidget(self.table, 30)

        # --- Right section: stacked visualizations ---
        right_layout = QVBoxLayout()

        # Graph 1: Linear signal
        self.figure_signal = Figure(figsize=(6, 3))
        self.canvas_signal = FigureCanvas(self.figure_signal)
        right_layout.addWidget(self.canvas_signal, 50)

        # Graph 2: Polar sonar radar
        self.figure_sonar = Figure(figsize=(6, 3))
        self.canvas_sonar = FigureCanvas(self.figure_sonar)
        right_layout.addWidget(self.canvas_sonar, 50)

        bottom_layout.addLayout(right_layout, 70)
        main_layout.addLayout(bottom_layout)

        # Run initial simulation
        self.run_simulation()

    # -------------------------------------------------------------------------
    # Simulation runner
    # -------------------------------------------------------------------------
    def run_simulation(self):
        """Reads parameters, generates data, runs analysis, and updates all views."""
        # Read parameters from inputs
        noise_threshold = float(self.inputs["Noise Threshold"].text())
        min_contact_size = float(self.inputs["Min Contact Size"].text())
        distance_factor = float(self.inputs["Distance Factor"].text())
        data_points = int(self.inputs["Data Points"].text())
        num_contacts = int(self.inputs["# Contacts"].text())

        # Generate and analyze data
        data, angles = generate_data(data_points, num_contacts)
        contacts, filtered = analyze(data, angles, noise_threshold, min_contact_size, distance_factor)

        # ---------------------------------------------------------------------
        # Update results table
        # ---------------------------------------------------------------------
        self.table.setRowCount(len(contacts))
        for row, c in enumerate(contacts):
            self.table.setItem(row, 0, QTableWidgetItem(f"{c['distance']:.1f}"))
            self.table.setItem(row, 1, QTableWidgetItem(f"{c['bearing']:.1f}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{c['size']:.1f}"))
            self.table.setItem(row, 3, QTableWidgetItem(c['type']))
            self.table.setItem(row, 4, QTableWidgetItem(f"{c['confidence']*100:.1f}%"))

        # ---------------------------------------------------------------------
        # Linear signal plot
        # ---------------------------------------------------------------------
        self.figure_signal.clear()
        ax1 = self.figure_signal.add_subplot(111)
        ax1.plot(angles, data, label="Raw Signal", color="gray", alpha=0.5)
        ax1.plot(angles, filtered, label="Filtered Signal", color="blue")

        for c in contacts:
            ax1.axvline(c["bearing"], color="red", linestyle="--", alpha=0.6)
            ax1.text(c["bearing"], c["peak"] + 3,
                     f"{c['type']} ({int(c['confidence']*100)}%)",
                     rotation=90, color="red", fontsize=8, ha='center')

        ax1.set_title("Linear Signal — Contact Detection")
        ax1.set_xlabel("Scan Angle (°)")
        ax1.set_ylabel("Signal Intensity")
        ax1.legend()
        ax1.grid(True)
        self.canvas_signal.draw()

        # ---------------------------------------------------------------------
        # Polar sonar view
        # ---------------------------------------------------------------------
        self.figure_sonar.clear()
        ax2 = self.figure_sonar.add_subplot(111, polar=True)
        ax2.set_title("Radar View — Polar Sonar Visualization", va='bottom')

        bearings = [np.deg2rad(c["bearing"]) for c in contacts]
        distances = [c["distance"] / 1000.0 for c in contacts]  # scale for display

        if contacts:
            ax2.scatter(bearings, distances, c='red', s=60, label="Contacts")
            for b, d, t in zip(bearings, distances, [c['type'] for c in contacts]):
                ax2.text(b, d, t, color='white', fontsize=7, ha='center')

        ax2.set_theta_zero_location("N")  # 0° = top (North)
        ax2.set_theta_direction(-1)       # Clockwise rotation
        ax2.set_facecolor("#002b36")      # Dark sonar background
        ax2.grid(True, color="green", linestyle="--", alpha=0.4)
        ax2.set_rlabel_position(225)
        ax2.legend(loc="lower left", fontsize=8)
        self.canvas_sonar.draw()


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SonarSimulator()
    window.show()
    sys.exit(app.exec())
