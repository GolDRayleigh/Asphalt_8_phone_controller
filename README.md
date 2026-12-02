# 🏎️ Asphalt 8 – Phone Motion Controller

Control **Asphalt 8 on your PC using your smartphone as a motion-based steering wheel!**

This project turns your smartphone into a wireless game controller by using its built-in motion sensors. Tilt your phone left or right to steer, tilt it forward or backward to activate Nitro or brake, and let your phone's accelerometer handle the input.

No physical controller required. Just your phone, your PC, and a browser.

---

## ✨ Features

- 📱 **Motion-Based Steering** – Tilt your phone left or right to control the car.
- 🚀 **Nitro Control** – Use phone orientation to activate Nitro.
- 🛑 **Brake & Drift** – Tilt in the opposite direction to brake or drift.
- 🌐 **Wireless Communication** – Send motion data from your phone to your PC over a network.
- ⚡ **Low-Latency Input** – Continuously processes motion data for responsive controls.
- 🎮 **Keyboard Emulation** – Converts motion data into keyboard inputs using Python.
- 🎯 **Customizable Sensitivity** – Adjust steering thresholds, deadzones, and calibration values.

---

## 🧠 How It Works

The project uses a simple client-server architecture.

Your smartphone acts as the controller, while your PC processes the incoming sensor data and translates it into keyboard inputs.

### System Architecture

```text
       SMARTPHONE
    ┌─────────────────┐
    │  Web Browser    │
    │                 │
    │ Accelerometer   │
    │      ↓          │
    │ Motion Data     │
    └────────┬────────┘
             │
             │ HTTP / JSON
             ▼
       PYTHON SERVER
    ┌─────────────────┐
    │  HTTP Server    │
    │                 │
    │ Data Processing │
    │      ↓          │
    │ Normalization   │
    │      ↓          │
    │ Threshold Logic │
    └────────┬────────┘
             │
             ▼
       KEYBOARD INPUT
    ┌─────────────────┐
    │  pydirectinput  │
    │                 │
    │ A / D → Steering│
    │ Space → Nitro   │
    │ S → Brake       │
    └────────┬────────┘
             │
             ▼
          ASPHALT 8