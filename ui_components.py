import streamlit as st
import textwrap
import plotly.graph_objs as go

def load_css():
    st.markdown("""
        <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700&family=Inter:wght@300;400;600&display=swap" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
        <style>
            /* --- GLOBAL THEME --- */
            .stApp {
               background-color: #0d1117; /* GitHub Dark Dimmed */
               color: #c9d1d9;
               font-family: 'Inter', sans-serif;
            }
            h1, h2, h3 {
                font-family: 'Orbitron', sans-serif;
                color: #ffffff !important;
                letter-spacing: 1px;
            }
            
            /* --- METRICS CARDS (Professional) --- */
            .metric-value { 
                font-family: 'Orbitron', sans-serif; 
                font-size: 3.5em; 
                font-weight: 700; 
                color: #58a6ff; 
                text-align: center;
                margin-bottom: 5px;
            }
            .metric-label {
                font-family: 'Inter', sans-serif;
                font-size: 0.85em;
                color: #8b949e;
                text-transform: uppercase;
                letter-spacing: 1.5px;
                text-align: center;
            }
            
            /* --- CARDS & CONTAINERS --- */
            .glass-card { 
                background: #161b22; 
                padding: 24px; 
                border-radius: 8px; 
                border: 1px solid #30363d; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                margin-bottom: 20px; 
            }
            
            /* --- SIDEBAR VISIBILITY FIXES --- */
            [data-testid="stSidebar"] {
                background-color: #010409;
                border-right: 1px solid #30363d;
            }
            [data-testid="stSidebarCollapsedControl"] {
                display: block !important;
                color: #ffffff !important;
                background-color: #238636 !important; /* Green for visibility */
                border-radius: 4px;
            }
            
            /* --- STATUS BADGES --- */
            .status-badge {
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: 600;
                font-family: 'Orbitron', sans-serif;
                text-align: center;
                border: 1px solid;
            }
            .status-optimal { background: rgba(35, 134, 54, 0.2); color: #3fb950; border-color: #238636; }
            .status-warning { background: rgba(187, 128, 9, 0.2); color: #d29922; border-color: #9a6700; }
            .status-poor { background: rgba(218, 54, 51, 0.2); color: #f85149; border-color: #da3633; }
            
            /* --- BUTTONS --- */
            .stButton > button {
                width: 100%;
                border-radius: 6px;
                font-weight: 600;
                border: 1px solid rgba(240, 246, 252, 0.1);
            }
            .stButton > button:hover {
                border-color: #8b949e;
            }
            
            /* --- TEXT OVERRIDES --- */
            p, label, span, div { color: #e6edf3; }
        </style>
    """, unsafe_allow_html=True)

def render_landing_page():
    st.markdown("""
    <style>
    .landing-container {
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        height: 80vh; text-align: center;
    }
    .landing-title { font-size: 4em; font-weight: bold; color: #58a6ff; font-family: 'Orbitron'; margin-bottom: 0; }
    .landing-subtitle { font-size: 1.5em; color: #8b949e; margin-top: 10px; }
    </style>
    <div class="landing-container">
        <div class="landing-title">PULSELENS</div>
        <div class="landing-subtitle">Non-Contact Biometric Intelligence</div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("INITIALIZE SYSTEM", type="primary", use_container_width=True):
            st.session_state.launched = True
            st.rerun()

def header():
    st.markdown("<h1 style='text-align: center; color: #58a6ff;'>PULSELENS DASHBOARD</h1>", unsafe_allow_html=True)

def system_footer():
    st.markdown("<div style='text-align: center; color: #8b949e; font-size: 0.8em; margin-top: 50px; border-top: 1px solid #30363d; padding-top: 10px;'>PulseLens v2.4 | P.O.S Algorithm | Local Processing</div>", unsafe_allow_html=True)

def status_card(status_text, status_type):
    return f"""
    <div class="glass-card">
        <div style="color: #8b949e; font-size: 0.8em; margin-bottom: 5px;">SYSTEM STATUS</div>
        <div class="status-badge status-{status_type}">{status_text}</div>
    </div>
    """

def metric_card(label, value, icon=""):
    return f"""
    <div class="glass-card" style="text-align: center;">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{icon} {label}</div>
    </div>
    """

def clinical_report_card(report):
    st.markdown(f"""
    <div class="glass-card" style="border-left: 4px solid #58a6ff;">
        <h3 style="margin-top:0; color:#58a6ff;">CLINICAL REPORT</h3>
        <p><strong>DIAGNOSIS:</strong> {report['Condition']}</p>
        <p><strong>SEVERITY:</strong> {report['Severity']}</p>
        <hr style="border-color: #30363d;">
        <p style="font-size: 0.9em; color: #c9d1d9;">{report['AI Assessment']}</p>
    </div>
    """, unsafe_allow_html=True)

def render_biofeedback_ui(current_bpm):
    if current_bpm > 100:
        html_content = textwrap.dedent("""
            <style>
            @keyframes breathe {
                0% { transform: scale(1); opacity: 0.6; }
                50% { transform: scale(1.5); opacity: 1; }
                100% { transform: scale(1); opacity: 0.6; }
            }
            .breathing-circle {
                width: 100px;
                height: 100px;
                background: radial-gradient(circle, #f85149 0%, transparent 70%);
                border-radius: 50%;
                margin: 20px auto;
                animation: breathe 4s ease-in-out infinite;
                display: flex;
                align-items: center;
                justify-content: center;
                border: 2px solid rgba(248, 81, 73, 0.5);
            }
            </style>
            <div class="glass-card" style="border: 1px solid #f85149; background: rgba(218, 54, 51, 0.1);">
                <h3 style="color: #f85149; text-align: center;"><i class="fas fa-exclamation-triangle"></i> HIGH STRESS DETECTED</h3>
                <div style="font-size: 1.2em; text-align: center; color: #f85149; margin-bottom: 10px;">BIO-SYNC CHALLENGE ACTIVE</div>
                <div class="breathing-circle">
                    <span style="font-size: 0.8em; color: white;">INHALE</span>
                </div>
                <div style="text-align: center; color: #c9d1d9; font-size: 0.9em;">Match your breath with the circle.</div>
            </div>
        """)
        st.markdown(html_content, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="glass-card" style="border: 1px solid #238636; background: rgba(35, 134, 54, 0.1);">
            <h3 style="color: #3fb950; text-align: center;"><i class="fas fa-check-circle"></i> OPTIMAL STATE</h3>
            <div style="text-align: center; color: #c9d1d9;">Heart Rate within normal resting range.</div>
        </div>
        """, unsafe_allow_html=True)

def render_graph(placeholder, x_data, y_data):
    if len(y_data) < 2: return
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(range(len(y_data))),
        y=y_data,
        mode='lines',
        line=dict(color='#58a6ff', width=2),
        fill='tozeroy',
        fillcolor='rgba(88, 166, 255, 0.1)'
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=0, b=0),
        height=150,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', zeroline=False, showticklabels=False)
    )
    
    placeholder.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
