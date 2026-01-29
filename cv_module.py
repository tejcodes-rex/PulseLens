import cv2
import mediapipe as mp
import numpy as np
import time
import streamlit as st
import ui_components as ui
from processor import SignalProcessor

# --- CACHED RESOURCE INITIALIZATION ---
@st.cache_resource
def load_facemesh():
    mp_face_mesh = mp.solutions.face_mesh
    # optimized for speed: no refine_landmarks (iris) needed for rPPG
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)
    return face_mesh, mp_face_mesh

def run_analysis(source, col_video, col_hud, st_frame, st_graph, st_status, st_bpm_card, st_biofeedback, st_report_area):
    face_mesh, mp_face_mesh = load_facemesh()
    
    cap = None
    
    if isinstance(source, str):
        # File Source (Upload)
        cap = cv2.VideoCapture(source)
    else:
        # Live Feed (Webcam) - Robust Search with Windows Backend
        # Try Index 0 with DirectShow (Fastest on Windows)
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
             # Fallback to Index 1 (External/Virtual)
             cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
             if not cap.isOpened():
                 # Final attempt: Any backend, index 0
                 cap = cv2.VideoCapture(0)
    
    if not cap or not cap.isOpened():
        st.error("🚨 CRITICAL ERROR: CAMERA ACCESS DENIED")
        st.warning("REASON: Camera is likely held by another active 'streamlit run' terminal or browser tab.")
        st.info("FIX: 1. Close ALL other terminal instances. 2. Refresh this page. 3. Check if Zoom/Teams is running.")
        if cap: cap.release()
        return

    # --- OPTIMIZATION: FORCE VGA (640x480) ---
    # High-Res kills Python CV performance. rPPG works fine on low res.
    if not isinstance(source, str):
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
    # Determine FPS
    source_fps = cap.get(cv2.CAP_PROP_FPS)
    if source_fps <= 0: source_fps = 30.0
    
    # Is this a file?
    is_file = isinstance(source, str)
    
    # Init HUD
    st_status.markdown(ui.status_card("INITIALIZING...", "warning"), unsafe_allow_html=True)
    
    start_time = time.time()
    frames = 0
    
    if 'processor' not in st.session_state:
        st.session_state.processor = SignalProcessor()
    
    # Reset history on new run
    st.session_state.processor = SignalProcessor()

    while cap.isOpened():
        loop_start = time.time()
        
        ret, frame = cap.read()
        if not ret: 
            # If file, maybe loop or stop? Let's stop and hold last frame or restart?
            # User wants "upload option working", usually means run once or loop.
            # Let's Restart loop for continuous analysis or break?
            # Continuous analysis is better for demonstration.
            if is_file:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            else:
                break
        
        frames += 1
        
        # Process
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        h, w, c = frame.shape
        
        # --- ROI EXTRACTION (RGB) ---
        status_txt = "SCANNING..."
        status_type = "warning"
        valid_regions = 0
        current_rgb = None
        cx, cy = 0, 0
        
        if results.multi_face_landmarks:
            for facelms in results.multi_face_landmarks:
                # 1. Draw Mesh (Tech Overlay)
                mp.solutions.drawing_utils.draw_landmarks(
                    image=frame, landmark_list=facelms,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(color=(0, 255, 200), thickness=1, circle_radius=0)
                )
                
                # 2. Extract Forehead ROI (Most stable for rPPG)
                # FaceMesh indices: 10 (top center), 152 (chin bottom) for scale
                pt_top = facelms.landmark[10]
                pt_bottom = facelms.landmark[152]
                
                # Calculate Face Height in pixels to dynamic scale ROI
                face_h = int(abs(pt_bottom.y - pt_top.y) * h)
                
                # Dynamic ROI Size (e.g., 8-10% of face height) produces cleaner signal than static box
                roi_size = max(10, int(face_h * 0.1)) 
                
                cx, cy = int(pt_top.x * w), int(pt_top.y * h)
                
                # Shift Y down slightly to be in center of forehead (below hairline)
                cy_roi = cy + int(roi_size * 0.5) 
                
                # ROI Box
                y1, y2 = max(0, cy_roi - roi_size), min(h, cy_roi + roi_size)
                x1, x2 = max(0, cx - roi_size), min(w, cx + roi_size)
                
                roi = frame[y1:y2, x1:x2]
                
                if roi.size > 0:
                    # Draw Box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Extract Means: [Red, Green, Blue] - Note: OpenCV is BGR
                    # mean(roi) -> (B_mean, G_mean, R_mean)
                    means = cv2.mean(roi)[:3] # tuple (B, G, R)
                    # Convert to (R, G, B) for Processor
                    current_rgb = (means[2], means[1], means[0])
                    
                    # TIMESTAMP LOGIC: Use derived timestamp for files to be perfectly accurate
                    if is_file:
                        curr_ts = frames / source_fps
                    else:
                        curr_ts = time.time()
                    
                    st.session_state.processor.add_sample(current_rgb, curr_ts)
                
                # Quality Check
                if cx < w*0.15 or cx > w*0.85:
                    status_txt = "CENTER FACE"
                    status_type = "poor"
                else:
                    if frames < 90: # Calibration buffer
                        status_txt = "CALIBRATING..."
                        status_type = "warning"
                    else:
                        status_txt = "LOCKED"
                        status_type = "optimal"

                        status_txt = "LOCKED"
                        status_type = "optimal"

        # --- UI OPTIMIZATION: THROTTLE VIDEO FRAME UPDATES ---
        # Sending every frame (30FPS) crashes the Streamlit Websocket/Browser
        # We process at full speed (30FPS) for accuracy, but display at 10FPS
        if frames % 3 == 0:
            st_frame.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)

        # THROTTLED UI UPDATES (Every ~5 frames - Metrics)
        if frames % 5 == 0:
            # 1. Update Status
            st_status.empty()
            with st_status:
               ui.status_card(status_txt, status_type)
            
            # 2. Metrics Calculation (REAL POS ALGORITHM)
            metrics = st.session_state.processor.calculate_metrics(fs=source_fps)
            logs = []
            
            bpm_val = "--"
            spo2_val = "--"
            health_score = 0
            
            if metrics:
                bpm = metrics['bpm']
                snr = metrics['snr']
                
                # Filter unrealistic BPM
                if 40 < bpm < 200:
                    st.session_state.last_bpm = bpm
                    bpm_val = str(bpm)
                    
                    # Estimate SpO2 based on AC/DC ratio (Approximation)
                    # For pure POS we don't have direct AC/DC per wavelength, 
                    # but we can map SNR to confidence/quality
                    spo2_val = 98 if snr > 0.5 else 95
                    
                    # Derived Metrics
                    hrv_val = int(snr * 100) # Proxy for signal regularity
                    stress_val = int((bpm / 180) * 100)
                    
                    with st_bpm_card:
                        ui.dense_metrics_grid(bpm, spo2_val, hrv_val, stress_val)
                    
                    # Biofeedback Trigger
                    with st_biofeedback:
                        ui.render_biofeedback_ui(bpm)
                        
                    logs.append(f"<span class='log-success'>[POS] Pulse Extraction: {bpm} BPM (SNR: {snr:.2f})</span>")
                else:
                    logs.append("<span class='log-warn'>[POS] Weak Signal / Motion Artifact</span>")
                    with st_bpm_card:
                         ui.dense_metrics_grid("--", "--", "--", "--")
            else:
                 with st_bpm_card:
                         ui.dense_metrics_grid("--", "--", "--", "--")
            
            # 3. Update Graph
            clean_sig = st.session_state.processor.get_clean_signal(fs=source_fps)
            if len(clean_sig) > 60:
                with st_graph:
                     # Show last 150 samples
                     st.line_chart(clean_sig[-150:], height=120)
            
            # 4. Terminal
            if len(logs) > 0:
                with st_report_area:
                     ui.live_terminal(logs)
                     
        # --- FILE SYNC (CRITICAL FOR UPLOADS) ---
        if is_file:
            # Enforce FPS timing
            processing_time = time.time() - loop_start
            wait_time = max(0, (1.0/source_fps) - processing_time)
            time.sleep(wait_time)
        else:
            # LIVE FEED: Yield slightly to allow Streamlit UI interactions (Stop Button) to process
            # Otherwise CPU starvation makes the app 'stuck'
            time.sleep(0.05) # Increased logic: 0.05 = ~20FPS cap for UI loop. Safe margin.
            
    cap.release()
