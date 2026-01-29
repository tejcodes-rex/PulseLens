# PulseLens: Contactless Biometric Diagnostics

**PulseLens** is a computer vision application that transforms standard webcams into medical-grade vital signs monitors. By implementing the **Plane-Orthogonal-to-Skin (POS)** algorithm, it extracts photoplethysmographic (rPPG) signals from a user's face to calculate Heart Rate (BPM), Heart Rate Variability (HRV), and Stress Levels in real-time—without any physical contact.

![PulseLens Dashboard](https://via.placeholder.com/800x400?text=PulseLens+Dashboard+Preview)

## 🩺 Core Capabilities

### 1. Remote Vitals Monitoring
*   **Heart Rate (BPM)**: Precision tracking using Green-channel FFT analysis (0.7Hz - 3.5Hz bandpass).
*   **Signal Quality (SNR)**: Real-time confidence scoring based on spectral density.
*   **Stress Index**: Algo-derived metric based on HRV (SDNN) approximation.

### 2. "Bio-Sync" Gamification (Human-in-the-Loop)
PulseLens turns passive monitoring into active therapy.
*   **Trigger**: If BPM exceeds 100, the system enters **INTERVENTION MODE**.
*   **Game Loop**: Users must synchronize their breathing with the visual guide to lower their heart rate.
*   **Win State**: Dropping below 100 BPM unlocks the "Target Achieved" status.

### 3. Automated Clinical Reporting
*   **Deterministic Logic**: Generates medical reports based on resting heart rate zones (Bradycardia/Normal/Tachycardia).
*   **Export**: One-click download of `.txt` medical records.
*   **Privacy**: 100% Local processing. No video data leaves the device.

---

## 🛠️ Technology Stack

*   **Google MediaPipe**: Facial Landmark Detection (468 points) & ROI Stabilization.
*   **OpenCV**: Frame capture, colorspace conversion, and real-time rendering.
*   **NumPy / SciPy**: Fast Fourier Transform (FFT) & Butterworth Bandpass Filtering.
*   **Streamlit**: Reactive frontend for the dashboard and session state management.

---

## 🚀 Installation & Setup

### Prerequisites
*   Python 3.8+
*   Webcam (Built-in or USB)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Application
```bash
streamlit run app.py
```

### 3. Usage
1.  **Grant Camera Access** when prompted.
2.  **Stay Still**: Allow the system 5-10 seconds to "LOCK" onto your forehead signal.
3.  **View Metrics**: Real-time graph shows your raw pulse wave.
4.  **Test Biofeedback**: Toggle "Force Intervention Mode" in the sidebar to simulate high stress.

---

## 🔬 How It Works (The Algorithm)

1.  **ROI Extraction**: Using MediaPipe, we isolate the forehead region, which is rich in capillary blood flow but stable against facial expressions.
2.  **Signal Separation**: We average the RGB pixel values of the ROI for every frame.
3.  **POS Projection**: The POS algorithm projects the RGB channels onto a plane orthogonal to the skin tone, canceling out motion noise (specular reflection) and isolating the absorption changes caused by blood volume (diffuse reflection).
4.  **FFT Analysis**: We apply a Fast Fourier Transform to find the dominant frequency in the human pulse range (40-200 BPM).

---

## 🏆 Hackathon Context

**Theme**: AI for Healthcare
**Innovation**: Bringing clinical-grade monitoring to consumer hardware using purely software-defined sensors.
**Google Tech**: Built on **MediaPipe**'s optimized on-device machine learning.

---

*PulseLens Technologies © 2026*
