import numpy as np
from scipy.signal import butter, filtfilt, welch

# --- Signal Processing Core ---

def butter_bandpass(lowcut, highcut, fs, order=5):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return b, a

def butter_bandpass_filter(data, lowcut, highcut, fs, order=5):
    b, a = butter_bandpass(lowcut, highcut, fs, order=order)
    y = filtfilt(b, a, data)
    return y

class SignalProcessor:
    def __init__(self):
        # Stores [Red, Green, Blue] tuples
        self.raw_signal = [] 
        self.timestamps = []
        self.bpm_history = [] 
        self.hrv_history = []
        
    def add_sample(self, rgb_tuple, timestamp):
        # rgb_tuple should be (R, G, B) means
        self.raw_signal.append(rgb_tuple) 
        self.timestamps.append(timestamp)
        # Keep ~15 seconds buffer (at 30fps = 450 samples)
        if len(self.raw_signal) > 450: 
            self.raw_signal.pop(0)
            self.timestamps.pop(0)
            
    def get_pos_signal(self, window_size=256):
        # Plane-Orthogonal-to-Skin (POS) Algorithm
        # Wang et al., 2016
        
        signal_len = len(self.raw_signal)
        if signal_len < 30: return np.zeros(signal_len)
        
        # Convert to numpy array: shape (N, 3) -> [R, G, B]
        rgb = np.array(self.raw_signal)
        
        # Use a sliding window overlap-add method for robustness OR simple projection if signal is short
        # For real-time, we compute POS on the whole current buffer
        
        # 1. Temporal Normalization
        # Divide by mean to remove DC component (lighting intensity)
        mean_rgb = np.mean(rgb, axis=0) # [mR, mG, mB]
        # Avoid divide by zero
        mean_rgb[mean_rgb == 0] = 1.0 
        
        Cn = rgb / mean_rgb 
        
        # 2. Projection
        # S1 = G - B
        # S2 = G + B - 2R
        # Cn columns: 0=R, 1=G, 2=B
        S1 = Cn[:, 1] - Cn[:, 2]
        S2 = Cn[:, 1] + Cn[:, 2] - 2 * Cn[:, 0]
        
        # 3. Tuning (Alpha)
        # Calculate std over the window
        std_S1 = np.std(S1)
        std_S2 = np.std(S2)
        
        if std_S2 == 0: alpha = 0
        else: alpha = std_S1 / std_S2
        
        # 4. Fusion
        H = S1 + alpha * S2
        
        # 5. Filament Filtering (Bandpass)
        # We assume fs ~ 30Hz generally, but we can make it dynamic
        return H

    def get_clean_signal(self, fs=30.0):
        if len(self.raw_signal) < fs: return np.array([0]*len(self.raw_signal))
        
        # Get POS projection
        pos_sig = self.get_pos_signal()
        
        # Bandpass Filter (0.7 Hz - 4 Hz) -> (42 BPM - 240 BPM)
        try:
            # We filter the calculated H signal
            filtered = butter_bandpass_filter(pos_sig, 0.7, 3.5, fs, order=3)
            
            # Normalize
            if np.max(np.abs(filtered)) > 0:
                normalized = filtered / np.std(filtered)
            else:
                normalized = filtered
            return normalized
        except:
            return pos_sig

    def calculate_metrics(self, fs=30.0):
        # Returns dict with 'bpm', 'hrv', 'snr', etc.
        if len(self.raw_signal) < fs * 4: return None
        
        clean_sig = self.get_clean_signal(fs)
        
        # --- FFT for BPM ---
        window_size = len(clean_sig)
        # Hamming window
        windowed = clean_sig * np.hamming(window_size)
        
        freqs = np.fft.rfftfreq(window_size, 1/fs)
        fft_mag = np.abs(np.fft.rfft(windowed))
        
        # Filter Interest Range: 0.7 - 3.5 Hz
        mask = (freqs >= 0.7) & (freqs <= 3.5)
        
        if not np.any(mask): return None
        
        masked_freqs = freqs[mask]
        masked_mags = fft_mag[mask]
        
        peak_idx = np.argmax(masked_mags)
        dominant_freq = masked_freqs[peak_idx]
        
        instant_bpm = dominant_freq * 60
        
        # --- Smoothing ---
        self.bpm_history.append(instant_bpm)
        if len(self.bpm_history) > 12: self.bpm_history.pop(0)
        
        # Robust Average (Median is better for rejecting artifacts)
        smooth_bpm = np.median(self.bpm_history)
        
        # --- HRV Analysis (Time Domain - SDNN approximation from sine wave) ---
        # Real HRV requires precise R-peak detection which is noisy on webcam.
        # We can approximate Signal Quality (SNR).
        
        # Signal Quality: Peak Energy / Total Energy
        total_energy = np.sum(fft_mag**2)
        peak_energy = np.sum(masked_mags**2) # Rough approx
        snr = peak_energy / (total_energy + 1e-6)
        
        return {
            "bpm": int(smooth_bpm),
            "snr": snr
        }
