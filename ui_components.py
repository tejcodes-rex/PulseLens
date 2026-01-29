import streamlit as st
import textwrap

def load_css():
    st.markdown(textwrap.dedent("""
        <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Roboto:wght@300;400;700&display=swap" rel="stylesheet">
        <style>
            /* --- BACKGROUND TEXTURE --- */
            .stApp {
                background-color: #0b0f19;
                background-image: 
                    linear-gradient(rgba(0, 255, 200, 0.03) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(0, 255, 200, 0.03) 1px, transparent 1px);
                background-size: 40px 40px;
                background-position: center top;
            }
            .stApp::before {
                content: "";
                position: absolute;
                top: 0; left: 0; width: 100%; height: 100%;
                background: radial-gradient(circle at 50% 50%, rgba(13, 17, 23, 0) 0%, rgba(13, 17, 23, 1) 90%);
                pointer-events: none;
            }

            /* --- TERMINAL LOG --- */
            .terminal-box {
                background: rgba(10, 10, 15, 0.9);
                border: 1px solid #30363d;
                border-radius: 4px;
                padding: 10px;
                font-family: 'Courier New', monospace;
                font-size: 0.7em;
                color: #58a6ff;
                height: 150px;
                overflow-y: hidden;
                display: flex;
                flex-direction: column-reverse;
            }
            .log-entry { margin-bottom: 2px; }
            .log-warn { color: #d29922; }
            .log-err { color: #f85149; }
            .log-success { color: #3fb950; }

            /* --- GLASSMORPHISM CARD --- */
            .glass-card {
                background: rgba(22, 27, 34, 0.7);
                backdrop-filter: blur(12px);
                -webkit-backdrop-filter: blur(12px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                padding: 24px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
                margin-bottom: 20px;
                transition: transform 0.2s ease-in-out;
            }
            .glass-card:hover {
                border-color: rgba(64, 196, 255, 0.4);
                box-shadow: 0 0 15px rgba(64, 196, 255, 0.2);
            }

            /* --- RESPONSIVE TYPOGRAPHY & LAYOUT --- */
            h1.app-title {
                font-family: 'Orbitron', sans-serif;
                font-size: clamp(32px, 5vw, 48px); /* Responsive Font */
                background: linear-gradient(90deg, #00C9FF 0%, #92FE9D 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-align: center;
                letter-spacing: 2px;
                margin-bottom: 0px;
                text-shadow: 0 0 20px rgba(0, 201, 255, 0.5);
            }
            
            /* Mobile Optimization */
            @media (max-width: 768px) {
                .glass-card {
                    padding: 15px;
                }
                .metric-value {
                    font-size: 2.5em !important;
                }
                /* Force column stacking if needed, though Streamlit handles this mostly. 
                   We add padding fix for mobile */
                .block-container {
                    padding-top: 1rem;
                    padding-left: 1rem;
                    padding-right: 1rem;
                }
            }

            h3.section-title {
                font-family: 'Orbitron', sans-serif;
                color: #94a3b8;
                font-size: 16px;
                letter-spacing: 1px;
                text-transform: uppercase;
                margin-bottom: 15px;
                border-bottom: 1px solid rgba(255,255,255,0.1);
                padding-bottom: 5px;
            }
            
            /* --- METRICS & HUD --- */
            .metric-value {
                font-family: 'Orbitron', sans-serif;
                font-size: 4em;
                font-weight: 700;
                color: #ffffff;
                text-align: center;
                text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
            }
            .metric-label {
                text-align: center;
                color: #64748b;
                font-size: 0.9em;
                letter-spacing: 1px;
                text-transform: uppercase;
            }
            .status-badge {
                padding: 5px 10px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 0.8em;
                text-transform: uppercase;
                white-space: nowrap; /* Prevent breaking on small screens */
            }
            .status-optimal { color: #4ade80; background: rgba(74, 222, 128, 0.1); border: 1px solid #4ade80; }
            .status-poor { color: #f87171; background: rgba(248, 113, 113, 0.1); border: 1px solid #f87171; }
            .status-warning { color: #fbbf24; background: rgba(251, 191, 36, 0.1); border: 1px solid #fbbf24; }
            
            /* --- PULSE ANIMATION --- */
            @keyframes pulse-red {
                0% { box-shadow: 0 0 0 0 rgba(255, 82, 82, 0.7); transform: scale(1); }
                70% { box-shadow: 0 0 0 10px rgba(255, 82, 82, 0); transform: scale(1.05); }
                100% { box-shadow: 0 0 0 0 rgba(255, 82, 82, 0); transform: scale(1); }
            }
            .heart-beat {
                animation: pulse-red 1s infinite;
                display: inline-block;
                color: #ff5252;
                font-size: 1.5em;
            }

            /* --- SIDEBAR --- */
            [data-testid="stSidebar"] {
                background-color: #0b0f19;
                border-right: 1px solid rgba(255,255,255,0.05);
            }
            
            /* --- REPORT CARD --- */
            .report-box {
                background: linear-gradient(145deg, #1e293b, #0f172a);
                border-left: 4px solid #3b82f6;
                padding: 20px;
                border-radius: 8px;
                margin-top: 20px;
            }
            
            /* --- RESET & BASICS OVERRIDE --- */
            #MainMenu, footer {visibility: hidden;}
            header {visibility: hidden;} 
            /* Show Sidebar Toggle even if header is hidden */
            [data-testid="collapsedControl"] {
                visibility: visible;
                color: #ffffff;
                top: 20px;
                left: 20px;
                background-color: rgba(22, 27, 34, 0.8);
                border-radius: 50%;
                padding: 5px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        </style>
    """), unsafe_allow_html=True)

def live_terminal(logs):
    log_html = "".join([f"<div class='log-entry'>{l}</div>" for l in logs[-8:]]) # Show last 8
    st.markdown(textwrap.dedent(f"""
        <div class="glass-card" style="padding: 15px;">
            <h3 class="section-title">SYSTEM LOGS</h3>
            <div class="terminal-box">
                {log_html}
            </div>
        </div>
    """), unsafe_allow_html=True)

def render_landing_page():
    st.markdown(textwrap.dedent("""
        <style>
            .landing-container {
                position: fixed;
                top: 0; left: 0;
                width: 100vw; height: 100vh;
                background: radial-gradient(circle at center, #1a202c 0%, #000000 100%);
                z-index: 9999;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                perspective: 1000px;
            }
            .hero-title {
                font-family: 'Orbitron', sans-serif;
                font-size: 6em;
                background: linear-gradient(to bottom, #ffffff, #94a3b8);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-shadow: 0 0 30px rgba(0, 201, 255, 0.5);
                margin-bottom: 20px;
                animation: float 6s ease-in-out infinite;
            }
            .hero-subtitle {
                font-family: 'Roboto', sans-serif;
                color: #64748b;
                font-size: 1.5em;
                letter-spacing: 5px;
                margin-bottom: 60px;
                text-transform: uppercase;
            }
            .enter-btn {
                padding: 15px 50px;
                background: transparent;
                border: 2px solid #58a6ff;
                color: #58a6ff;
                font-family: 'Orbitron', sans-serif;
                font-size: 1.2em;
                cursor: pointer;
                transition: all 0.3s;
                border-radius: 4px;
                text-transform: uppercase;
                letter-spacing: 2px;
                position: relative;
                overflow: hidden;
            }
            .enter-btn:hover {
                background: #58a6ff;
                color: #000;
                box-shadow: 0 0 30px #58a6ff;
            }
            @keyframes float {
                0% { transform: translateY(0px) rotateX(0deg); }
                50% { transform: translateY(-20px) rotateX(5deg); }
                100% { transform: translateY(0px) rotateX(0deg); }
            }
            /* Hidden Streamlit sidebar on landing */
            [data-testid="stSidebar"] { display: none; }
            [data-testid="collapsedControl"] { display: none; }
            
            /* --- FORCE BUTTON ON TOP & STYLE IT --- */
            div.stButton > button:first-child {
                z-index: 10000 !important;
                position: relative;
                background: rgba(0,0,0,0.5);
                border: 2px solid #58a6ff;
                color: #58a6ff;
                font-family: 'Orbitron', sans-serif;
                font-size: 1.5em; /* Larger */
                padding: 15px 40px;
                text-transform: uppercase;
                letter-spacing: 2px;
                transition: all 0.3s ease;
                box-shadow: 0 0 20px rgba(88, 166, 255, 0.2);
            }
            div.stButton > button:first-child:hover {
                background: #58a6ff;
                color: #0b0f19;
                box-shadow: 0 0 40px rgba(88, 166, 255, 0.6);
                border-color: #58a6ff;
            }
            div.stButton > button:first-child:active {
                transform: scale(0.98);
            }

            /* --- HEAVY SCI-FI CONTROL CONSOLE --- */
            .control-deck {
                background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
                border: 2px solid #30363d;
                border-top: 4px solid #58a6ff;
                border-bottom: 4px solid #58a6ff;
                border-radius: 12px;
                padding: 25px;
                margin-top: 30px;
                box-shadow: 
                    0 0 20px rgba(88, 166, 255, 0.1),
                    inset 0 0 50px rgba(0,0,0,0.8);
                position: relative;
                overflow: hidden;
            }
            /* Decorative Grid Background for Console */
            .control-deck::before {
                content: "";
                position: absolute;
                top: 0; left: 0; width: 100%; height: 100%;
                background-image: 
                    linear-gradient(rgba(88, 166, 255, 0.03) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(88, 166, 255, 0.03) 1px, transparent 1px);
                background-size: 20px 20px;
                pointer-events: none;
                z-index: 0;
            }
            
            .deck-header {
                font-family: 'Orbitron', monospace;
                color: #58a6ff;
                font-size: 1.2em;
                letter-spacing: 4px;
                text-transform: uppercase;
                margin-bottom: 20px;
                border-bottom: 1px solid rgba(88, 166, 255, 0.3);
                padding-bottom: 10px;
                text-shadow: 0 0 10px rgba(88, 166, 255, 0.5);
                display: flex;
                justify-content: space-between;
                align-items: center;
                z-index: 1;
                position: relative;
            }
            
            /* Status Indicators (Fake LEDs) */
            .led-indicator {
                display: inline-block;
                width: 12px; height: 12px;
                background-color: #2ea043;
                border-radius: 50%;
                box-shadow: 0 0 10px #2ea043;
                margin-right: 8px;
            }
            .led-off { background-color: #30363d; box-shadow: none; }
            
            /* --- SIDEBAR BUTTONS (Keep Compact) --- */
            [data-testid="stSidebar"] div.stButton > button {
                height: 50px;
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
            }

            /* --- MAIN AREA BUTTONS (Standard Default) --- */
            div.stButton > button {
                position: relative;
                z-index: 2;
                height: 60px; 
                width: 100%;
                background: linear-gradient(180deg, #1f2937 0%, #111827 100%);
                border: 1px solid #374151;
                border-left: 4px solid #58a6ff; 
                color: #e5e7eb;
                font-family: 'Orbitron', sans-serif;
                font-size: 1.1em;
                letter-spacing: 2px;
                text-transform: uppercase;
                transition: all 0.2s ease;
                box-shadow: 0 4px 6px rgba(0,0,0,0.3);
                border-radius: 4px;
            }
            div.stButton > button:hover {
                background: linear-gradient(180deg, #374151 0%, #1f2937 100%);
                border-color: #58a6ff;
                box-shadow: 0 0 15px rgba(88, 166, 255, 0.3);
                color: #fff;
                transform: translateY(-2px);
            }
            div.stButton > button:active {
                transform: translateY(1px);
            }
            div.stButton > button:active {
                transform: translateY(2px);
            }

            /* --- RESPONSIVE ADJUSTMENTS --- */
            @media (max-width: 768px) {
                /* On Mobile, shrink huge buttons slightly but keep them dominant */
                div.stButton > button {
                    height: 180px !important;
                    font-size: 1.5em !important;
                }
                /* Landing Page Text scaling */
                .hero-title {
                    font-size: 4em !important;
                }
            }
            /* Secondary / Reset Button Style */
            /* --- HERO SECTION FOR MAIN CTA --- */
            .hero-container {
                background: rgba(13, 17, 23, 0.7);
                border: 1px solid rgba(88, 166, 255, 0.3);
                border-radius: 16px;
                padding: 40px;
                text-align: center;
                position: relative;
                box-shadow: 0 0 30px rgba(0,0,0,0.5);
                backdrop-filter: blur(10px);
                margin-top: 40px;
                
                /* Animated Border Gradient */
                background-image: linear-gradient(45deg, rgba(88, 166, 255, 0.1) 0%, transparent 100%);
            }
            .hero-container::before {
                content: "";
                position: absolute;
                top: -2px; left: -2px; right: -2px; bottom: -2px;
                background: linear-gradient(45deg, #58a6ff, transparent, #2ea043);
                z-index: -1;
                border-radius: 18px;
                opacity: 0.3;
            }
            .hero-title {
                font-family: 'Orbitron', sans-serif;
                font-size: 2.5em;
                color: #ffffff;
                text-shadow: 0 0 10px rgba(88, 166, 255, 0.8);
                margin-bottom: 10px;
            }
            .hero-subtitle {
                color: #8b949e;
                font-family: 'Roboto', sans-serif;
                font-size: 1.1em;
                margin-bottom: 30px;
            }
            
            /* Tech Corners */
            .tech-corner {
                position: absolute;
                width: 20px; height: 20px;
                border-color: #58a6ff;
                border-style: solid;
            }
            .tl { top: 10px; left: 10px; border-width: 2px 0 0 2px; }
            .tr { top: 10px; right: 10px; border-width: 2px 2px 0 0; }
            .bl { bottom: 10px; left: 10px; border-width: 0 0 2px 2px; }
            .br { bottom: 10px; right: 10px; border-width: 0 2px 2px 0; }
        </style>
        
        <div class="landing-container">
            <div class="hero-title">PULSE<span style="color: #58a6ff; -webkit-text-fill-color: #58a6ff;">LENS</span></div>
            <div class="hero-subtitle">Biometric Diagnostics System</div>
        </div>
    """), unsafe_allow_html=True)
    
    # Button placement mock - Spacer to push button down
    st.markdown("<div style='height: 55vh'></div>", unsafe_allow_html=True)
    
    # Centering the button using columns
    _, col, _ = st.columns([1, 2, 1])
    with col:
        if st.button("INITIALIZE SYSTEM", type="primary", use_container_width=True):
             st.session_state.launched = True
             st.rerun()

def header():
    st.markdown(textwrap.dedent("""
        <div style="text-align: center; padding: 20px 0 40px 0;">
            <h1 class="app-title">PULSE<span style="color: white; -webkit-text-fill-color: white;">LENS</span></h1>
            <p style="color: #64748b; letter-spacing: 2px; font-size: 12px; margin-top: -5px;">NEXT-GEN BIOMETRIC DIAGNOSTICS</p>
        </div>
    """), unsafe_allow_html=True)

def metric_card(label, value, unit="", subtext=None):
    sub_html = f"<div style='color: #4ade80; font-size: 0.8em; margin-top: 5px;'>{subtext}</div>" if subtext else ""
    st.markdown(textwrap.dedent(f"""
        <div class="glass-card">
            <h3 class="section-title">{label}</h3>
            <div class="metric-value">{value}<span style="font-size: 0.4em; color: #94a3b8; margin-left: 5px;">{unit}</span></div>
            {sub_html}
        </div>
    """), unsafe_allow_html=True)

def status_card(status_text, status_type="optimal"):
    color_class = f"status-{status_type.lower()}"
    st.markdown(textwrap.dedent(f"""
        <div class="glass-card" style="padding: 15px; display: flex; justify-content: space-between; align-items: center;">
            <span style="color: #94a3b8; font-family: 'Orbitron'; font-size: 0.9em;">SIGNAL QUALITY</span>
            <span class="status-badge {color_class}">{status_text}</span>
        </div>
    """), unsafe_allow_html=True)

def clinical_report_card(report_data):
    # Logic for Condition Color
    cond = report_data['Condition']
    color = "#4ade80" # Green default
    if "Tachy" in cond or "Brady" in cond:
        color = "#f87171" # Red
        
    st.markdown(textwrap.dedent(f"""
        <div class="glass-card">
            <h3 class="section-title">AI CLINICAL ANALYSIS</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 15px;">
                <div>
                    <div style="font-size: 0.8em; color: #64748b;">PATIENT ID</div>
                    <div style="font-family: monospace; color: #e2e8f0;">{report_data['Patient ID']}</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.8em; color: #64748b;">SEVERITY</div>
                    <div style="color: {color}; font-weight: bold;">{report_data['Severity']}</div>
                </div>
            </div>
            
            <div style="background: rgba(0,0,0,0.3); padding: 15px; border-radius: 8px; border: 1px solid {color};">
                <div style="color: {color}; font-size: 1.2em; font-weight: bold; margin-bottom: 5px;">{cond}</div>
                <div style="color: #cbd5e1; font-style: italic; font-size: 0.95em;">"{report_data['AI Assessment']}"</div>
            </div>
            
            <div style="text-align: right; margin-top: 10px; font-size: 0.7em; color: #475569;">
                ANALYSIS METHOD: P.O.S. ALGORITHM (Local) | CONFIDENCE: HIGH
            </div>
        </div>
    """), unsafe_allow_html=True)

def dense_metrics_grid(bpm, spo2, hrv, stress):
    st.markdown(textwrap.dedent(f"""
        <style>
            .monitor-grid {{
                display: grid;
                /* Responsive Grid: Auto-fit columns (min 100px wide), creating natural flow */
                grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
                gap: 10px;
                margin-bottom: 10px;
            }}
            /* Tuning for mobile specifically */
            @media (max-width: 640px) {{
                .monitor-grid {{
                    grid-template-columns: repeat(2, 1fr); /* Force 2x2 on mobile for density */
                }}
                .monitor-val {{
                    font-size: 1.4em !important;
                }}
            }}
            .monitor-item {{
                background: rgba(13, 17, 23, 0.8);
                border: 1px solid rgba(56, 139, 253, 0.2);
                border-radius: 8px;
                padding: 10px;
                text-align: center;
                position: relative;
                overflow: hidden;
            }}
            .monitor-item::before {{
                content: '';
                position: absolute;
                top: 0; left: 0; width: 4px; height: 100%;
                background: #3fb950;
            }}
            .monitor-label {{
                font-size: 0.7em;
                color: #8b949e;
                letter-spacing: 1px;
                text-transform: uppercase;
                margin-bottom: 5px;
            }}
            .monitor-val {{
                font-family: 'Orbitron', monospace;
                font-size: 1.8em;
                color: #fff;
                font-weight: bold;
            }}
            .monitor-unit {{
                font-size: 0.4em;
                color: #58a6ff;
            }}
            .stress-bar {{
                height: 4px;
                background: #30363d;
                border-radius: 2px;
                margin-top: 5px;
                overflow: hidden;
            }}
            .stress-fill {{
                height: 100%;
                background: linear-gradient(90deg, #3fb950, #f85149);
                width: {stress}%;
            }}
        </style>
        
        <div class="monitor-grid">
            <div class="monitor-item">
                <div class="monitor-label">HEART RATE</div>
                <div class="monitor-val">{bpm}<span class="monitor-unit"> BPM</span></div>
            </div>
            <div class="monitor-item">
                <div class="monitor-label">SpO2</div>
                <div class="monitor-val">{spo2}<span class="monitor-unit"> %</span></div>
            </div>
            <div class="monitor-item" style="border-left: 4px solid #a371f7 !important;">
                <div class="monitor-label">HRV (SDNN)</div>
                <div class="monitor-val">{hrv}<span class="monitor-unit"> MS</span></div>
            </div>
            <div class="monitor-item" style="border-left: 4px solid #f85149 !important;">
                <div class="monitor-label">STRESS IDX</div>
                <div class="monitor-val">{stress}<span class="monitor-unit"> %</span></div>
                <div class="stress-bar"><div class="stress-fill"></div></div>
            </div>
        </div>
    """), unsafe_allow_html=True)

def system_footer():
    st.markdown(textwrap.dedent("""
        <div style="
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            background: #010409;
            border-top: 1px solid #30363d;
            padding: 5px 20px;
            display: flex;
            justify-content: space-between;
            font-family: monospace;
            font-size: 0.7em;
            color: #484f58;
            z-index: 999;
        ">
            <div>SYSTEM: ONLINE | ver 2.4.0-RC</div>
            <div>LATENCY: 12ms | SERVER: US-EAST-4</div>
            <div>PULSELENS TECHNOLOGIES © 2026</div>
        </div>
    """), unsafe_allow_html=True)

def render_biofeedback_ui(current_bpm):
    # --- GAMIFICATION LOGIC ---
    # Goal: Get BPM < 100.
    # Progress Calculation:
    # If BPM is 140, progress is 0%. If BPM is 100, progress is 100%.
    # Range of "Stress" is approx 40 BPM (100 to 140).
    excess = max(0, current_bpm - 100)
    progress_pct = 100
    
    if current_bpm >= 100:
        # GAME MODE: ACTIVE
        # Calculate visual progress (Closer to 100 BPM = Higher Bar)
        progress_pct = max(0, 100 - int((excess / 40) * 100))
        
        status_header = "⚠️ BIO-METRIC WARNING"
        header_color = "#ff4b4b"
        bg_color = "rgba(40, 10, 10, 0.8)"
        border_color = "#ff4b4b"
        
        main_instruction = "STABILIZE VITALS"
        sub_text = "MATCH BREATHING RHYTHM TO BAR"
        
        # Breathing Animation: 4s cycle (4s in, 4s out is too slow? Standard is 4-7-8 or similar. Let's do 4s total loop ~15 breaths/min is fast, 6s is better for calming (10 bpm))
        # Let's do 5s loop => 12 breaths/min (calming)
        anim_class = "breathing-active"
        
    else:
        # GAME MODE: WON
        progress_pct = 100
        status_header = "✅ SYSTEM STABILIZED"
        header_color = "#00cc88"
        bg_color = "rgba(10, 40, 20, 0.6)"
        border_color = "#00cc88"
        
        main_instruction = "TARGET ACHIEVED"
        sub_text = "COGNITIVE STATE: OPTIMAL"
        anim_class = "breathing-idle"

    # --- HTML / CSS (MINIFIED FOR ROBUSTNESS) ---
    # Markdown parsers are sensitive to newlines/indentation. Minifying removes all ambiguity.
    html_content = f"""<style>@keyframes breath-cycle{{0%{{transform:scale(0.8);opacity:0.5;border-color:{header_color};}}50%{{transform:scale(1.1);opacity:1;border-color:#fff;box-shadow:0 0 30px {header_color};}}100%{{transform:scale(0.8);opacity:0.5;border-color:{header_color};}}}}.mission-container{{background:linear-gradient(135deg,{bg_color},#0b0f19);border:2px solid {border_color};border-radius:12px;padding:20px;text-align:center;position:relative;overflow:hidden;box-shadow:0 0 20px rgba(0,0,0,0.5);margin-top:15px;}}.mission-container::after{{content:" ";display:block;position:absolute;top:0;left:0;bottom:0;right:0;background:linear-gradient(rgba(18,16,16,0) 50%,rgba(0,0,0,0.25) 50%),linear-gradient(90deg,rgba(255,0,0,0.06),rgba(0,255,0,0.02),rgba(0,0,255,0.06));z-index:2;background-size:100% 2px,3px 100%;pointer-events:none;}}.mission-header{{font-family:'Orbitron',bold;color:{header_color};font-size:1.1em;letter-spacing:2px;border-bottom:1px solid {border_color};padding-bottom:8px;margin-bottom:20px;text-shadow:0 0 10px {border_color};}}.breathing-ring{{width:120px;height:120px;border:6px solid {header_color};border-radius:50%;margin:0 auto 20px auto;display:flex;align-items:center;justify-content:center;font-size:1.5em;font-weight:bold;color:#fff;background:rgba(0,0,0,0.3);}}.breathing-active{{animation:breath-cycle 6s infinite ease-in-out;}}.breathing-idle{{border-color:{header_color};box-shadow:0 0 15px {header_color};}}.instruction-main{{font-size:1.4em;font-weight:bold;color:#fff;margin-bottom:5px;font-family:'Orbitron';}}.instruction-sub{{color:#94a3b8;font-size:0.8em;text-transform:uppercase;letter-spacing:1px;margin-bottom:15px;}}.progress-track{{width:100%;height:12px;background:#1f2937;border-radius:6px;overflow:hidden;border:1px solid #374151;}}.progress-fill{{height:100%;background:repeating-linear-gradient(45deg,{header_color},{header_color} 10px,#fff 10px,#fff 12px);transition:width 0.5s ease;box-shadow:0 0 15px {header_color};}}</style><div class="mission-container"><div class="mission-header">{status_header}</div><div class="breathing-ring {anim_class}">{current_bpm}</div><div class="instruction-main">{main_instruction}</div><div class="instruction-sub">{sub_text}</div><div style="display:flex;justify-content:space-between;font-size:0.7em;color:{header_color};margin-bottom:4px;"><span>CURRENT STABILITY</span><span>{progress_pct}%</span></div><div class="progress-track"><div class="progress-fill" style="width:{progress_pct}%;"></div></div></div>"""
    st.markdown(html_content, unsafe_allow_html=True)
