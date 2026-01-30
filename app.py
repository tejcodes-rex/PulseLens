import streamlit as st
import tempfile
import time
import textwrap
import logging
import ui_components as ui
from processor import SignalProcessor
from cv_module import run_analysis

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- 1. User Interface Setup ---
st.set_page_config(
    page_title="PulseLens Pro",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded" 
)

# Load CSS
ui.load_css()

# --- 2. Sidebar Configuration ---
mode = "Live Neural Feed (Webcam)" # Default

with st.sidebar:
    st.markdown("### <i class='fas fa-microchip'></i> SYSTEM CONTROL", unsafe_allow_html=True)
    mode = st.radio("Input Source", ("Live Neural Feed (Webcam)", "Historical Data (Video)"))
    
    st.markdown("---")
    st.markdown("### <i class='fas fa-gamepad'></i> MISSION CONTROL", unsafe_allow_html=True)
    
    if mode == "Live Neural Feed (Webcam)":
         st.info("Direct Feed Selected. Use Dashboard Controls.")
            
    elif mode == "Historical Data (Video)":
         st.info("Video Source Selected. Upload file below.")
    
    st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)
    if st.button("REBOOT SYSTEM", use_container_width=True): 
        st.session_state.processor = SignalProcessor()
        st.session_state.last_bpm = None
        st.session_state.clinical_report = None
        st.session_state.sensor_active = False
        st.rerun()

    st.markdown("---")
    st.markdown("---")
    st.markdown("### <i class='fas fa-heart-pulse'></i> BIO-REGULATION", unsafe_allow_html=True)
    
    # FORCE INTERVENTION - With Disclaimer
    force_intervention = st.checkbox("Force Intervention Mode", help="Override sensor data to demo Biofeedback")
    
    st.markdown("---")
    report_btn = st.button("GENERATE CLINICAL REPORT", type="primary", use_container_width=True)
    st.markdown("---")
    st.info("INSTRUCTIONS:\n1. Ensure good lighting.\n2. Keep head still.\n3. Wait for 'LOCKED' status.")
    st.sidebar.success("SECURE CONNECTION ESTABLISHED")

# Main Grid: Left for Feed, Right for HUD
col_video, col_hud = st.columns([0.65, 0.35], gap="large")

with col_video:
    st_frame = st.empty()
    st_graph = st.empty()

with col_hud:
    st_status = st.empty()
    st_bpm_card = st.empty()
    st_biofeedback = st.empty() 
    st_report_area = st.empty()
    
# --- LOGIC HANDLING ---

# Determine BPM for Biofeedback Logic
current_bpm = st.session_state.get('last_bpm') or 0

# If Force Mode is ON, override logic
if force_intervention:
    current_bpm = 120 # Simulate High Stress

# Render Biofeedback if we have a signal or if forced
if current_bpm > 0 or force_intervention:
    with st_biofeedback:
        ui.render_biofeedback_ui(current_bpm)

# --- REPORT GENERATION LOGIC (Placed BEFORE Execution Loop) ---
if report_btn:
    # STOP SENSOR to show report clearly
    st.session_state.sensor_active = False
    
    if st.session_state.get('last_bpm'):
        diagnosis = "NORMAL SINUS RHYTHM"
        severity = "LOW RISK"
        assessment = "Subject displays consistent cardiac rhythm with normal variability. No signs of arrhythmia or acute distress."
        
        bpm = st.session_state.last_bpm
        if bpm > 100:
            diagnosis = "SINUS TACHYCARDIA"
            severity = "MODERATE ELEVATION"
            assessment = "Elevated heart rate detected > 100 BPM. Suggests physiological arousal, physical exertion, or acute stress response. Monitor for persistence."
        elif bpm < 60:
            diagnosis = "BRADYCARDIA"
            severity = "LOW (ATHLETIC) / MONITOR"
            assessment = "Resting heart rate below 60 BPM. Common in athletes, but may indicate vagal tone dominance or conduction delay if symptomatic."
            
        st.session_state.clinical_report = {
            "Patient ID": "SUB-2026-X89",
            "Condition": diagnosis,
            "Severity": severity,
            "AI Assessment": assessment
        }
        st.toast("✅ Report Generated Successfully!", icon="📄")
    else:
        st.toast("⚠️ No Biosignal Locked! Run sensor first.", icon="❌")

# Render Report if it exists (Persist across reruns)
if st.session_state.get('clinical_report'):
    with col_hud:
        ui.clinical_report_card(st.session_state.clinical_report)
        
        # DOWNLOAD BUTTON
        report_text = f"""
PULSELENS - AUTOMATED CLINICAL REPORT
-------------------------------------
DATE: {time.strftime("%Y-%m-%d %H:%M:%S")}
PATIENT ID: {st.session_state.clinical_report['Patient ID']}
-------------------------------------
DIAGNOSIS: {st.session_state.clinical_report['Condition']}
SEVERITY:  {st.session_state.clinical_report['Severity']}

ASSESSMENT:
{st.session_state.clinical_report['AI Assessment']}

-------------------------------------
ANALYSIS BY: P.O.S. ALGORITHM (Computer Vision)
CONFIDENCE: HIGH
        """
        st.download_button(
            label="📄 DOWNLOAD MEDICAL RECORD",
            data=report_text,
            file_name="PulseLens_Report.txt",
            mime="text/plain",
            use_container_width=True
        )

# --- EXECUTION ---

if mode == "Live Neural Feed (Webcam)":
    
    # --- State Management Filler ---
    if 'sensor_active' not in st.session_state:
        st.session_state.sensor_active = True # Default On
    if 'processor' not in st.session_state:
        st.session_state.processor = SignalProcessor()

    # --- BUTTONS ---
    if not st.session_state.processor.raw_signal and not st.session_state.sensor_active:
       st.markdown("<div style='height: 50px'></div>", unsafe_allow_html=True)
       st.markdown("""
        <div class="hero-container">
            <h2 class="hero-title" style="text-align:center; color:#58a6ff; font-family:'Orbitron'">SYSTEM ONLINE</h2>
            <p class="hero-subtitle" style="text-align:center; color:gray">NEURAL LINK ACTIVE. WAITING FOR INPUT.</p>
        </div>
       """, unsafe_allow_html=True)
       
    col_btn1, col_btn2 = st.columns(2, gap="medium")
    
    def start_sensor():
        st.session_state.sensor_active = True
        st.session_state.processor = SignalProcessor() # Reset processor
        st.session_state.last_bpm = None
        st.session_state.error_log = None # Clear errors

    def stop_sensor():
        st.session_state.sensor_active = False
        st.session_state.stop_analysis = True # Explicit flag for CV loop

    with col_btn1:
        if not st.session_state.sensor_active:
            st.button("🔴 ACTIVATE SENSOR", use_container_width=True, type="primary", on_click=start_sensor)
        else:
            st.button("⏹️ STOP SENSOR", use_container_width=True, on_click=stop_sensor)
    
    # --- SENSOR LOOP ---
    if st.session_state.sensor_active:
         try:
             # HARDWARE SYNC: When re-running (e.g. checkbox toggle), camera needs time to free up.
             with st.status("🔄 SYNCHRONIZING HARDWARE...", expanded=True) as status:
                 st.write("Releasing Camera Lock...")
                 time.sleep(1.5) # Critical wait for Windows Camera stack
                 st.write("Acquiring Signal Lock...")
                 status.update(label="NEURAL LINK ESTABLISHED", state="complete", expanded=False)
             
             # Reset stop flag
             st.session_state.stop_analysis = False
             run_analysis(0, col_video, col_hud)
             
         except Exception as e:
             st.session_state.error_log = f"CRITICAL ERROR: {str(e)}"
             print(f"DEBUG ERROR: {e}")
        
         # If loop ends naturally without stop, it crashed
         if st.session_state.sensor_active and not st.session_state.get('stop_analysis', False):
              st.session_state.sensor_active = False

elif mode == "Historical Data (Video)":
    uploaded_file = st.file_uploader("Select MP4 File", type=['mp4', 'mpeg4'], help="Limit 200MB per file")
    
    if uploaded_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False) 
        tfile.write(uploaded_file.read())
        
        if st.button("▶️ ANALYZE RECORDING", type="primary", use_container_width=True):
             st.session_state.stop_analysis = False
             run_analysis(tfile.name, col_video, col_hud)

# Error Display
if st.session_state.get('error_log'):
    st.error(st.session_state.error_log)
    if st.button("CLEAR ERROR"):
        st.session_state.error_log = None
        st.rerun()
