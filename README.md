# 🚗 Gesture-Based Racing Game Control using Python, MediaPipe & OpenCV

This project allows you to control **any racing game** using **hand gestures** through your webcam.  
It works with games played in a **web browser**, **PC games that use arrow keys**, or **emulator-based racing games**.

The system uses **MediaPipe Hands** for gesture detection and **pynput** to simulate keyboard inputs.

---

## 📌 Features

- 🖐️ **Open hand → Accelerate**
- ✊ **Fist → Brake**
- 👉👈 **Index finger tilt → Steering (Left / Right)**
- 🎮 Works with any game that uses **arrow keys** for controls
- 🧠 Smart angle-based gesture detection
- ⚡ Real-time webcam control (25–40 FPS)

---

## 🧰 Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Python 3.10** | Main programming language |
| **OpenCV** | Webcam frame capture, image processing |
| **MediaPipe Hands** | Finger and hand landmark detection |
| **pynput** | Keyboard event simulation |
| **Math (atan2)** | Angle-based steering |

> ⚠️ Important: MediaPipe requires Python **3.10 or 3.11**.  
> It does **not work on Python 3.12+**, so Python 3.10 is recommended.

---

## 🔧 Installation Guide

### 1️⃣ Install Python 3.10

Download Python 3.10.11 from:  
https://www.python.org/downloads/release/python-31011/

During installation:
- ✔ Check **Add Python to PATH**
- ✔ Install pip

---

### 2️⃣ Install required libraries

Open Terminal / CMD and run:

```bash
pip install opencv-python
pip install mediapipe
pip install pynput
