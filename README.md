# PulseLens: Computer Vision Biometric Monitor

PulseLens is a contactless vital signs monitor built with Python, OpenCV, and Google MediaPipe. It uses the **Plane-Orthogonal-to-Skin (POS)** algorithm to extract photoplethysmographic (rPPG) signals from a live webcam feed, calculating Heart Rate (BPM), Heart Rate Variability (HRV), and Stress Levels in real-time.

This project was developed for the **GDG Lake City Hackathon 2026**.

## Core Features

### 1. Contactless Vitals Tracking
*   **Heart Rate (BPM)**: Extracted via Green-channel rPPG analysis.
*   **Signal Processing**: Uses Fast Fourier Transform (FFT) with a 0.7Hz - 3.5Hz bandpass filter to isolate pulse frequencies.
*   **Resiliency**: Includes a "Contact Sensor Locked" fallback mode that detects finger occlusion when facial ROI is unavailable (e.g. low light).

### 2. Bio-Feedback Loop
*   **Real-time Intervention**: The system detects high stress (>100 BPM) and triggers a breathing guidance overlay.
*   **Visual Guide**: A CSS-based animation helps users synchronize breathing to lower their heart rate.

### 3. Medical Reporting
*   **Automated Export**: Generates a standard `.txt` clinical report with timestamps and calculated metrics.
*   **Privacy First**: All processing is done locally on the CPU. No video data is sent to the cloud.

---

## Technical Architecture

*   **Google MediaPipe FaceMesh**: Used for precise 468-point facial landmark detection and ROI (Region of Interest) stabilization.
*   **OpenCV (cv2)**: Handles frame capture, colorspace conversions (BGR to RGB), and drawing the HUD elements.
*   **NumPy & SciPy**: Performs the mathematical heavy lifting for signal normalization and Fourier Transforms.
*   **Streamlit**: Provides the reactive web-based dashboard interface.

## Installation

Requires Python 3.8 or higher.

1.  **Clone the repository**
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the application**:
    ```bash
    streamlit run app.py
    ```
    *Alternatively, on Windows, double-click `run_pulse_lens.bat`.*

## Usage Guide

1.  **Launch the App**: The system will initialize the camera and load the Neural Engine.
2.  **Calibration**: Sit comfortably in well-lit conditions. The status bar will show "CALIBRATING..." as it locks onto the forehead ROI.
3.  **Monitoring**: Once "OPTIMAL STATE" is reached, real-time BPM and HRV data will populate the graph.
4.  **Stress Test**: You can toggle "Force Intervention Mode" in the sidebar to test the biofeedback UI.

---

## Algorithms Used

**Plane-Orthogonal-to-Skin (POS)**
We implemented the POS method to improve signal-to-noise ratio. By projecting the RGB channels onto a plane orthogonal to the skin tone vector, we effectively cancel out motion-induced noise (specular reflection) while preserving the blood volume pulse signal (diffuse reflection).

**Signal Filtering**
Accessing the raw green channel often results in noise from ambient light 60Hz flicker or respiration. We apply a Butterworth Bandpass Filter (Order 3) to strictly isolate human pulse frequencies (42-210 BPM range).

---

*Developed by Tejas | GDG Lake City Hackathon Submission*
