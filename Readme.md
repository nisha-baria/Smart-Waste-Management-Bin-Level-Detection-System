## 🗑️ Smart Waste Management & Bin Level Detection System

An enterprise-grade, IoT-powered Smart City solution designed to optimize urban waste logistics. Using an ESP32 NodeMCU, ultrasonic spatial mapping (HC-SR04), and microclimate analysis (DHT11), this system monitors container fill levels, detects garbage decomposition risks, and visualizes live telemetry in an interactive web dashboard.

This repository features both Production ESP32 Firmware (C++) and a Standalone Python Simulation (Streamlit + Pandas), allowing you to run and showcase the project with or without physical hardware.

## 💡 Project Overview & Solution

⚠️ The Problem

Traditional waste collection operates on fixed schedules, wasting fuel and labor on empty bins, while ignoring overflowing, smelly bins in high-traffic zones.

✔️ Our IoT Solution

Volumetric Level Sensing: Tracks spatial bin depth in real-time.
Microclimate & Odor Analysis: Measures temperature and humidity to detect organic decomposition risks.
Optimized Route Logistics: Auto-triggers collection alerts when capacity exceeds 80%, saving 25%-35% in municipal operations.

## 🎨 System Architecture
 [ Physical Bin Sensors ] ──(ESP32 NodeMCU)──► [ MQTT Payload / JSON ]
                                                        │
  [ Streamlit Web Server ] ◄──(Pandas CSV Logger)◄──────┘

## 💻 Tech Stack

Firmware: C++ (Arduino ESP32 Core)
Frontend Dashboard: Streamlit (Python 3.8+)
Data Engineering: Pandas & CSV Log Storage
Charts & Gauges: Plotly Express & Plotly Graph Objects
Protocols: MQTT / HTTP REST APIs

## 📂 Repository Structure

'''text
Smart-Waste-Management-Bin-Level-Detection-System/
│
├── firmware/
│   └── smart_bin_esp32.ino      # ESP32 C++ Production Firmware
│
├── hardware_design/
│   └── circuit_diagram.md       # Pinouts & safe wiring schematic (ASCII)
│
├── python_simulation/
│   ├── main.py                  # Standalone data generator & CSV logger
│   └── dashboard.py             # Premium Streamlit web application
│
├── reports/
│   └── waste_logs.csv           # Persistent telemetry database
│
└── README.md                    # Project documentation

## ⚙️ Step-by-Step Execution (Simulation Mode)

Run the entire real-time data pipeline locally in just 3 steps.

Step 1: Install Dependencies
pip install streamlit pandas plotly requests

Step 2: Start Data Telemetry Generator (Terminal 1)
cd python_simulation
python main.py
Keep this terminal running.

Step 3: Run the Streamlit Dashboard (Terminal 2)

cd python_simulation
streamlit run dashboard.py

## 📊 Live Dashboard Features

KPI Metrics Hub: Real-time monitoring of fill level, distance, temperature, humidity, and alerts.
Dynamic Capacity Gauge: Interactive circular progress visualization.
Time-Series Analysis: Live toggles to trace fill history and decomposition trends.
Report Exporter: Dedicated button to instantly download historical data logs as CSV.
