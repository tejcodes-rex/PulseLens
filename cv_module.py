import cv2
import time
import numpy as np
import mediapipe as mp
import streamlit as st
import ui_components as ui

def run_analysis(source, col_video, col_hud):
    """
    Main CV Loop.
    Args:
        source: 0 (Webcam) or file path (Video)
        col_video: Streamlit column for video feed
        col_hud: Streamlit column for metrics
    """
    
    mp_face_mesh = mp.solutions.face_mesh
    
    # Initialize Camera with Robust Failover
    cap = None
    if isinstance(source, int):
        # 1. Try Default
        cap = cv2.VideoCapture(source)
        time.sleep(0.5) # Warmup
        
        # 2. Try DirectShow (Windows)
        if not cap or not cap.isOpened():
             cap = cv2.VideoCapture(source, cv2.CAP_DSHOW)
             
        # 3. Try Index 1
        if not cap or not cap.isOpened():
             cap = cv2.VideoCapture(1)
    else:
        # Video File
        cap = cv2.VideoCapture(source)
        
    if not cap or not cap.isOpened():
        st.error("❌ CAMERA FAILED TO INITIALIZE")
        return

    # Init Processor
    processor = st.session_state.processor
    
    # Init HUD placeholders (passed from app.py via columns, but we need to create them inside column context? 
    # No, app.py passed the column objects. We can use .empty() on them?
    # Actually, app.py passed the columns. We should use:
    with col_hud:
        st_status = st.empty()
        st_bpm_card = st.empty()
        st_biofeedback = st.empty()
        st_report_area = st.empty() # Placeholder for clearing
        
    with col_video:
        st_frame = st.empty()
        st_graph = st.empty()
    
    st_status.markdown(ui.status_card("INITIALIZING SENSOR...", "warning"), unsafe_allow_html=True)
    
    frames = 0
    missed_frames = 0
    start_time = time.time()
    
    with mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=False, min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
        while cap.isOpened():
            # Stop if user clicked Stop (e.g. Generate Report)
            if st.session_state.get("stop_analysis", False):
                break
                
            # Throttle (Max 30 FPS)
            time.sleep(0.01)
            
            ret, frame = cap.read()
            if not ret:
                if isinstance(source, str): # Loop video
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    missed_frames += 1
                    if missed_frames > 50: # High tolerance
                        st.error("❌ SENSOR SIGNAL LOST")
                        break
                    time.sleep(0.01)
                    continue
            
            missed_frames = 0 
            frames += 1

            # Flip
            if isinstance(source, int):
                 frame = cv2.flip(frame, 1)
                 
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, c = frame.shape
            
            # --- VISION PIPELINE ---
            results = face_mesh.process(rgb_frame)
            
            green_val = 0
            roi_valid = False
            
            if results.multi_face_landmarks:
                for facelms in results.multi_face_landmarks:
                    # ROI: Forehead
                    # 10=Top, 151=TopMid, 9=Mid, 338=Right, 297=Left
                    roi_points = [10, 338, 297, 151] 
                    roi_coords = []
                    for id in roi_points:
                        lm = facelms.landmark[id]
                        roi_coords.append((int(lm.x * w), int(lm.y * h)))
                    
                    x_list = [c[0] for c in roi_coords]
                    y_list = [c[1] for c in roi_coords]
                    x_min, x_max = min(x_list), max(x_list)
                    y_min, y_max = min(y_list), max(y_list)
                    
                    try:
                        roi = frame[y_min:y_max, x_min:x_max]
                        if roi.size > 0:
                            avg_green = np.mean(roi[:, :, 1])
                            green_val = avg_green
                            roi_valid = True
                            
                            # Draw Visuals
                            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
                            cv2.putText(frame, "LOCKED", (x_min, y_min-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    except:
                        pass
            else:
                # FALLBACK: Finger Mode (Center Crop)
                cx, cy = w//2, h//2
                roi_size = 40
                roi = frame[cy-roi_size:cy+roi_size, cx-roi_size:cx+roi_size]
                
                if roi.size > 0:
                    avg_color = np.mean(roi, axis=(0,1))
                    avg_red = avg_color[2]
                    # Check if Red Channel is dominant (Simple Skin/Blood check)
                    if avg_red > avg_color[0] + 10 and avg_red > avg_color[1] + 10:
                        green_val = avg_color[1] # Still use Green channel for PPG
                        roi_valid = True
                        cv2.rectangle(frame, (cx-roi_size, cy-roi_size), (cx+roi_size, cy+roi_size), (0, 0, 255), 2)
                        cv2.putText(frame, "CONTACT SENSOR LOCKED", (cx-60, cy-60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

            # --- PROCESS SIGNAL ---
            curr_time = time.time()
            metrics = processor.process_frame(green_val, curr_time)

            # --- SMART STATUS LOGIC ---
            # Determine System State for UI
            avg_brightness = np.mean(rgb_frame)
            
            # Default State
            status_text = "SYSTEM IDLE"
            status_kind = "warning"
            
            if roi_valid:
                if metrics['bpm'] > 0:
                    # FULL LOCK
                    if metrics['bpm'] > 100:
                        status_text = "HIGH STRESS"
                        status_kind = "poor"
                    else:
                        status_text = "OPTIMAL STATE"
                        status_kind = "optimal"
                else:
                    # ROI Found, but Buffer Logic is stabilizing
                    status_text = "CALIBRATING..." 
                    status_kind = "warning"
            else:
                # No ROI Found
                if avg_brightness < 40:
                    status_text = "LOW LIGHT ERROR"
                    status_kind = "poor"
                else:
                    status_text = "SEARCHING SUBJECT..."
                    status_kind = "warning"

            # --- UPDATE UI ---
            st_frame.image(frame, channels="BGR", use_container_width=True)
            
            # Update Graphs (Frequency: every 4 frames for smooth look)
            if frames % 4 == 0:
                 ui.render_graph(st_graph, processor.timestamps, processor.filtered_signal)
            
            # Update HUD (Frequency: every 4 frames for fast feedback)
            if frames % 4 == 0:
                st_status.markdown(ui.status_card(status_text, status_kind), unsafe_allow_html=True)
                
                if roi_valid and metrics['bpm'] > 0:
                    st_bpm_card.markdown(ui.metric_card("HEART RATE", f"{int(metrics['bpm'])} BPM", "❤️"), unsafe_allow_html=True)
                    st.session_state.last_bpm = metrics['bpm']
                    
                    with st_biofeedback:
                         ui.render_biofeedback_ui(metrics['bpm'])
                         
                    st_report_area.empty()
                else:
                    # Show "---" if not locked
                    st_bpm_card.markdown(ui.metric_card("HEART RATE", "-- BPM", "❤️", ), unsafe_allow_html=True)
                    st_biofeedback.empty()

    cap.release()
