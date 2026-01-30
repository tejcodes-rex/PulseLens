import numpy as np
from scipy.signal import butter, filtfilt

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
        self.raw_signal = [] # List of floats (Green Channel)
        self.timestamps = []
        self.filtered_signal = []
        self.bpm_history = []
        
    def process_frame(self, green_val, timestamp):
        """
        Main entry point from cv_module.
        Args:
            green_val (float): Mean green intensity of ROI
            timestamp (float): Current time
        Returns:
            dict: {'bpm': float, 'snr': float}
        """
        # Add to buffer
        self.raw_signal.append(green_val)
        self.timestamps.append(timestamp)
        
        # Keep Buffer Size (e.g. 300 frames = ~10s at 30fps)
        MAX_BUFFER = 900 # 30s
        if len(self.raw_signal) > MAX_BUFFER:
            self.raw_signal.pop(0)
            self.timestamps.pop(0)
            
        metrics = {'bpm': 0, 'snr': 0}
        
        # Need at least ~64 frames (2s) to detect meaningful BPM
        if len(self.raw_signal) < 64:
            self.filtered_signal = list(np.zeros(len(self.raw_signal))) # Pad with zeros
            return metrics
            
        # --- PROCESSING ---
        try:
            # 1. Bandpass Filter (0.7Hz - 4.0Hz -> 42 - 240 BPM)
            fs = 30.0 # Assumed FPS. For better accuracy, calc from timestamps.
            # Dynamic FPS Calculation
            if len(self.timestamps) > 10:
                duration = self.timestamps[-1] - self.timestamps[0]
                if duration > 0:
                     fs = len(self.timestamps) / duration
            
            clean_signal = butter_bandpass_filter(self.raw_signal, 0.7, 4.0, fs, order=4)
            self.filtered_signal = clean_signal.tolist() # Store for Graph
            
            # 2. FFT
            n = len(clean_signal)
            freqs = np.fft.rfftfreq(n, d=1/fs)
            fft_mag = np.abs(np.fft.rfft(clean_signal))
            
            # 3. Find Peak (BPM)
            # Mask out frequencies outside human range
            mask = (freqs >= 0.7) & (freqs <= 4.0)
            valid_freqs = freqs[mask]
            valid_mags = fft_mag[mask]
            
            if len(valid_mags) > 0:
                peak_idx = np.argmax(valid_mags)
                peak_freq = valid_freqs[peak_idx]
                bpm = peak_freq * 60.0
                
                # 4. Smoothing / Logic
                metrics['bpm'] = bpm
                
                # 5. SNR
                # Ratio of Peak Power to Total Power in band
                total_power = np.sum(valid_mags)
                if total_power > 0:
                    metrics['snr'] = valid_mags[peak_idx] / total_power
                    
        except Exception as e:
            print(f"Signal Processing Error: {e}")
            
        return metrics
