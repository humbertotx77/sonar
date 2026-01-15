import numpy as np
import matplotlib.pyplot as plt
import random

# Parámetros similares a los del código C
MAX_SIGNALS = 720
g_noise_threshold = 10
g_min_contact_size = 0.2
g_distance_factor = 1500

# --- Simulación de datos (equivalente a generate_data) ---
def generate_data(data_points=360, num_contacts=5):
    data = np.random.uniform(5, 10, size=data_points)  # ruido de fondo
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

# --- Análisis de datos (equivalente a analyze) ---
def analyze(data, angles):
    filtered = np.copy(data)
    for i in range(1, len(data) - 1):
        filtered[i] = (data[i - 1] + data[i] + data[i + 1]) / 3.0

    contacts = []
    i = 0
    while i < len(filtered):
        if filtered[i] > g_noise_threshold:
            start = i
            while i < len(filtered) and filtered[i] > g_noise_threshold:
                i += 1
            end = i - 1
            width = end - start + 1

            if width >= g_min_contact_size:
                segment = filtered[start:end + 1]
                peak_strength = np.max(segment)
                peak_idx = np.argmax(segment) + start
                bearing = angles[peak_idx]
                distance = (100 - peak_strength) * g_distance_factor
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

# --- Ejecutar simulación ---
data, angles = generate_data()
contacts, filtered = analyze(data, angles)

# --- Visualización ---
plt.figure(figsize=(12, 6))
plt.plot(angles, data, label="Raw Signal", color="gray", alpha=0.5)
plt.plot(angles, filtered, label="Filtered Signal", color="blue")

# marcar los contactos detectados
for c in contacts:
    plt.axvline(c["bearing"], color="red", linestyle="--", alpha=0.6)
    plt.text(c["bearing"], c["peak"] + 3, f"{c['type']} ({int(c['confidence']*100)}%)",
             rotation=90, color="red", fontsize=8, ha='center')

plt.title("Simulación de Sonar — Detección de Contactos")
plt.xlabel("Ángulo de escaneo (°)")
plt.ylabel("Intensidad de señal")
plt.legend()
plt.grid(True)
plt.show()

# Mostrar tabla como en el C
print("\nDetected contacts:")
print("------------------------------------------------------")
print("  Distance (m) | Bearing | Size (m) | Type | Confidence")
print("------------------------------------------------------")
for i, c in enumerate(contacts):
    print(f"{i+1:2d}: {c['distance']:8.1f} | {c['bearing']:7.1f}° | {c['size']:7.1f} | "
          f"{c['type']:<14} | {c['confidence']*100:5.1f}%")
