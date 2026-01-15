# Sonar Detection Simulator (Interactive Radar View)

## Short Description
A Python-based simulator that emulates a sonar system scanning a 360° field, detecting objects ("contacts") with real-time visualizations and analysis.

---

## Extended Description
This application simulates a sonar system similar to a C sonar analysis module. It generates synthetic sonar signal data and identifies potential contacts based on signal intensity. The program provides a full-featured GUI with adjustable parameters, allowing users to tune detection thresholds, contact size sensitivity, and distance scaling.  

Key features include:

- **Adjustable Simulation Parameters**: Users can set noise thresholds, minimum contact size, data points per scan, number of contacts, and distance scaling factors.
- **Real-Time Graph Updates**: A single click runs the simulation and updates both graphs and the contact table instantly.
- **Two Visualizations**:
  1. **Linear Signal Graph** – Shows raw and filtered signals with detected contacts marked.
  2. **Polar Radar View** – Displays a radar-style sonar visualization with detected contacts plotted by bearing and distance.
- **Contact Table**: Lists all detected contacts with properties such as distance (meters), bearing (degrees), size, type (Rock/Structure, Vessel, Marine Life, Unknown), and confidence.
- **Synthetic Data Generation**: Randomized noise with configurable number of contacts and strength, mimicking realistic sonar readings.
- **Analysis Module**: Simple 3-point moving average filter, peak detection above noise threshold, contact classification, and distance estimation.

This simulator is ideal for:

- Testing sonar signal processing algorithms.
- Demonstrating contact detection logic.
- Educational purposes in marine and radar signal simulations.
- Visualization of detection parameters in a controllable environment.

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/sonar-detection-simulator.git
cd sonar-detection-simulator

# Create a Python environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

Usage
python sonar_simulator.py


Author
Jose Humberto Aguilar
November 12, 2025
Python 3 (PySide6 + Matplotlib + NumPy)