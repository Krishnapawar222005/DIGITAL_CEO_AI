import streamlit as st
import requests
import uuid
import time
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Digital CEO AI - Virtual Boardroom",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend API URL
API_URL = "http://localhost:8000/api"

# Inject Custom CSS for premium Glassmorphism Dark Mode
st.markdown("""
<style>
    /* Main theme modifications */
    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #F8FAFC;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.95);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Titles and text colors */
    h1, h2, h3 {
        font-family: 'Outfit', 'Inter', sans-serif !important;
        background: linear-gradient(to right, #38BDF8, #818CF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700 !important;
    }
    
    /* Custom container/card class */
    .glass-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(10px);
    }
    
    .agent-card {
        background: rgba(15, 23, 42, 0.6);
        border-left: 4px solid #38BDF8;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
        border-top: 1px solid rgba(255, 255, 255, 0.03);
        border-right: 1px solid rgba(255, 255, 255, 0.03);
        border-bottom: 1px solid rgba(255, 255, 255, 0.03);
    }
    
    .agent-name-cfo { border-left-color: #F59E0B; }
    .agent-name-cto { border-left-color: #10B981; }
    .agent-name-cmo { border-left-color: #8B5CF6; }
    .agent-name-coo { border-left-color: #EC4899; }
    .agent-name-risk { border-left-color: #EF4444; }
    .agent-name-ceo { border-left-color: #38BDF8; }
    
    .status-badge {
        font-size: 0.8rem;
        padding: 4px 8px;
        border-radius: 12px;
        font-weight: bold;
        float: right;
    }
    .status-active {
        background-color: rgba(56, 189, 248, 0.2);
        color: #38BDF8;
        animation: pulse 1.5s infinite;
    }
    .status-done {
        background-color: rgba(16, 185, 129, 0.2);
        color: #10B981;
    }
    .status-pending {
        background-color: rgba(255, 255, 255, 0.05);
        color: rgba(255, 255, 255, 0.3);
    }
    
    @keyframes pulse {
        0% { opacity: 0.6; }
        50% { opacity: 1; }
        100% { opacity: 0.6; }
    }
</style>
""", unsafe_allow_html=True)

# Main Title & Subtitle
st.title("Digital CEO AI")
st.write("### Multi-Agent Virtual Boardroom")

# Example Prompts
example_prompts = [
    "Should I launch my AI startup in India or the US?",
    "Should I build a B2B SaaS product or a D2C e-commerce business?",
    "Should we hire more software developers or invest in marketing channels?",
    "Which product feature should we prioritize: Enterprise Security or Mobile App?"
]

# Sidebar: History of previous boardroom decisions
with st.sidebar:
    st.markdown("### 🏛️ Boardroom Archive")
    st.write("Select a past session to review reports:")
    
    try:
        response = requests.get(f"{API_URL}/sessions")
        if response.status_code == 200:
            sessions = response.json()
            if sessions:
                for s in sessions:
                    date_str = datetime.fromisoformat(s['timestamp']).strftime('%Y-%m-%d %H:%M')
                    btn_label = f"💼 {s['question'][:30]}...\n({date_str})"
                    if st.sidebar.button(btn_label, key=s['session_id']):
                        st.session_state.selected_session_id = s['session_id']
                        st.session_state.custom_question = "" # Reset custom input
            else:
                st.info("No past sessions found. Start a new boardroom analysis!")
        else:
            st.error("Failed to connect to backend history service.")
    except Exception:
        st.warning("Start backend server (uvicorn) to view session archives.")

# Check and initialize Session State variables
if 'selected_session_id' not in st.session_state:
    st.session_state.selected_session_id = None
if 'custom_question' not in st.session_state:
    st.session_state.custom_question = ""
if 'active_analysis' not in st.session_state:
    st.session_state.active_analysis = False

# Layout columns for user input
col1, col2 = st.columns([2, 1])

with col1:
    user_q = st.text_area(
        "Submit your strategic business question to the boardroom:",
        value=st.session_state.custom_question,
        placeholder="Enter your strategic business problem here...",
        height=100
    )
    
    # Run boardroom button
    btn_run = st.button("🚀 Convene Boardroom", use_container_width=True)

with col2:
    st.write("💡 **Example Strategic Prompts:**")
    for prompt in example_prompts:
        if st.button(prompt, key=f"ex_{prompt}"):
            st.session_state.custom_question = prompt
            st.rerun()

# Run the Boardroom Analysis
if btn_run and user_q:
    st.session_state.selected_session_id = str(uuid.uuid4())
    st.session_state.active_analysis = True
    
    st.write("---")
    st.write("### 🏛️ Virtual Boardroom Live Debate")
    
    # Progress cards placeholders
    cfo_p = st.empty()
    cto_p = st.empty()
    cmo_p = st.empty()
    coo_p = st.empty()
    risk_p = st.empty()
    ceo_p = st.empty()
    
    # Helper function to display card state
    def update_card(placeholder, name, class_suffix, status, content=""):
        badge_class = "status-active" if status == "Analyzing" else ("status-done" if status == "Completed" else "status-pending")
        symbol = "⏳" if status == "Analyzing" else ("✅" if status == "Completed" else "💤")
        
        body_text = f"<p style='margin-top: 8px; font-size: 0.95rem; white-space: pre-wrap;'>{content}</p>" if content else ""
        placeholder.markdown(f"""
        <div class="agent-card agent-name-{class_suffix}">
            <span class="status-badge {badge_class}">{symbol} {status}</span>
            <strong style="font-size: 1.1rem; color: #F8FAFC;">{name} Agent</strong>
            {body_text}
        </div>
        """, unsafe_allow_html=True)

    # Initial state
    update_card(cfo_p, "CFO", "cfo", "Analyzing", "Calculating ROI and break-even points...")
    update_card(cto_p, "CTO", "cto", "Pending")
    update_card(cmo_p, "CMO", "cmo", "Pending")
    update_card(coo_p, "COO", "coo", "Pending")
    update_card(risk_p, "Risk Officer", "risk", "Pending")
    update_card(ceo_p, "CEO", "ceo", "Pending")
    
    # Execute API call in background while simulating dynamic frontend progression
    # We will trigger the API call, and periodically check SQLite database for results
    import threading
    api_result = {"status": "pending", "data": None, "error": None}
    
    session_id_val = st.session_state.selected_session_id
    
    def trigger_api(sess_id, question):
        try:
            r = requests.post(f"{API_URL}/analyze", json={
                "question": question,
                "session_id": sess_id
            }, timeout=300)
            if r.status_code == 200:
                api_result["data"] = r.json()
                api_result["status"] = "success"
            else:
                api_result["error"] = r.text
                api_result["status"] = "failed"
        except Exception as e:
            api_result["error"] = str(e)
            api_result["status"] = "failed"
            
    t = threading.Thread(target=trigger_api, args=(session_id_val, user_q))
    t.start()
    
    # Loop and monitor database for intermediate agent logs
    completed_agents = set()
    while t.is_alive():
        time.sleep(2)
        try:
            # Poll session data from backend to retrieve agent logs
            r = requests.get(f"{API_URL}/sessions/{session_id_val}")
            if r.status_code == 200:
                s_data = r.json()
                responses = s_data.get("responses", [])
                
                # Update completed cards based on DB status
                for resp in responses:
                    agent = resp["agent_name"]
                    text = resp["response_text"]
                    
                    if agent == "CFO" and "CFO" not in completed_agents:
                        update_card(cfo_p, "CFO", "cfo", "Completed", text)
                        completed_agents.add("CFO")
                        update_card(cto_p, "CTO", "cto", "Analyzing", "Evaluating architectural stack viability...")
                    elif agent == "CTO" and "CTO" not in completed_agents:
                        update_card(cto_p, "CTO", "cto", "Completed", text)
                        completed_agents.add("CTO")
                        update_card(cmo_p, "CMO", "cmo", "Analyzing", "Conducting demographic and CAGR research...")
                    elif agent == "CMO" and "CMO" not in completed_agents:
                        update_card(cmo_p, "CMO", "cmo", "Completed", text)
                        completed_agents.add("CMO")
                        update_card(coo_p, "COO", "coo", "Analyzing", "Evaluating scaling and legal structures...")
                    elif agent == "COO" and "COO" not in completed_agents:
                        update_card(coo_p, "COO", "coo", "Completed", text)
                        completed_agents.add("COO")
                        update_card(risk_p, "Risk Officer", "risk", "Analyzing", "Synthesizing mitigation matrices...")
                    elif agent == "RiskOfficer" and "RiskOfficer" not in completed_agents:
                        update_card(risk_p, "Risk Officer", "risk", "Completed", text)
                        completed_agents.add("RiskOfficer")
                        update_card(ceo_p, "CEO", "ceo", "Analyzing", "Formulating synthesis and exporting PDF...")
        except Exception:
            pass

    t.join()
    
    # Handle completion status
    if api_result["status"] == "success":
        # Final query updates to ensure all cards are displayed correctly
        try:
            r = requests.get(f"{API_URL}/sessions/{session_id_val}")
            if r.status_code == 200:
                s_data = r.json()
                for resp in s_data.get("responses", []):
                    agent = resp["agent_name"]
                    text = resp["response_text"]
                    if agent == "CFO": update_card(cfo_p, "CFO", "cfo", "Completed", text)
                    elif agent == "CTO": update_card(cto_p, "CTO", "cto", "Completed", text)
                    elif agent == "CMO": update_card(cmo_p, "CMO", "cmo", "Completed", text)
                    elif agent == "COO": update_card(coo_p, "COO", "coo", "Completed", text)
                    elif agent == "RiskOfficer": update_card(risk_p, "Risk Officer", "risk", "Completed", text)
                    elif agent == "CEO": update_card(ceo_p, "CEO", "ceo", "Completed", text)
        except Exception:
            pass
            
        st.success("Boardroom consensus reached! Check the synthesis summary below.")
        time.sleep(1)
        st.rerun()
    else:
        st.error(f"Boardroom session encountered an error: {api_result['error']}")

# Display Selected Session Analysis
if st.session_state.selected_session_id and not st.session_state.active_analysis:
    st.write("---")
    
    try:
        response = requests.get(f"{API_URL}/sessions/{st.session_state.selected_session_id}")
        if response.status_code == 200:
            data = response.json()
            session = data["session"]
            responses = data["responses"]
            
            # 1. Executive Title & PDF Download
            header_col1, header_col2 = st.columns([3, 1])
            with header_col1:
                st.markdown(f"### 💼 Analysis for: *\"{session['question']}\"*")
            with header_col2:
                pdf_download_url = f"{API_URL}/reports/{session['session_id']}"
                try:
                    pdf_response = requests.get(pdf_download_url)
                    if pdf_response.status_code == 200:
                        st.download_button(
                            label="📥 Download Executive PDF",
                            data=pdf_response.content,
                            file_name=f"Executive_Brief_{session['session_id'][:8]}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    else:
                        st.error("Executive PDF is not ready yet.")
                except Exception as e:
                    st.error(f"Error loading PDF: {str(e)}")
                
            st.write("")
            
            # 2. Executive summary scorecard layout
            sum_col1, sum_col2 = st.columns([3, 1])
            with sum_col1:
                st.markdown(f"""
                <div class="glass-card">
                    <h4>Executive Summary</h4>
                    <p style="font-size:1.05rem; line-height:1.6; color:#E2E8F0;">{session['summary']}</p>
                </div>
                """, unsafe_allow_html=True)
            with sum_col2:
                # Confidence Score Ring/Gauge
                conf = int(session['confidence'])
                st.markdown(f"""
                <div class="glass-card" style="text-align: center;">
                    <h4>Confidence Score</h4>
                    <h1 style="font-size: 4rem; background: linear-gradient(to right, #10B981, #3B82F6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{conf}%</h1>
                    <p style="color: #A0AEC0; font-size:0.9rem;">Boardroom Consensus Strength</p>
                </div>
                """, unsafe_allow_html=True)
                
            # 3. Pros and Cons columns
            pro_col, con_col = st.columns(2)
            with pro_col:
                pros_list_html = "".join([f"<li style='margin-bottom:8px;'>🟢 {item}</li>" for item in session['pros']])
                st.markdown(f"""
                <div class="glass-card" style="border-top: 4px solid #10B981;">
                    <h4 style="color:#10B981;">Strategic Advantages (Pros)</h4>
                    <ul style="list-style-type: none; padding-left: 0; font-size:0.95rem; line-height:1.5;">
                        {pros_list_html}
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            with con_col:
                cons_list_html = "".join([f"<li style='margin-bottom:8px;'>🔴 {item}</li>" for item in session['cons']])
                st.markdown(f"""
                <div class="glass-card" style="border-top: 4px solid #EF4444;">
                    <h4 style="color:#EF4444;">Drawbacks & Barriers (Cons)</h4>
                    <ul style="list-style-type: none; padding-left: 0; font-size:0.95rem; line-height:1.5;">
                        {cons_list_html}
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                
            # 4. Recommendation & 30-Day Plan
            rec_col, plan_col = st.columns([2, 1])
            with rec_col:
                st.markdown(f"""
                <div class="glass-card" style="border-top: 4px solid #38BDF8;">
                    <h4>Recommended Action Path</h4>
                    <p style="font-size:1.05rem; line-height:1.6; color:#E2E8F0;">{session['recommendation']}</p>
                </div>
                """, unsafe_allow_html=True)
            with plan_col:
                st.markdown("<div class='glass-card' style='border-top: 4px solid #8B5CF6;'><h4>Next 30-Day Action Plan</h4>", unsafe_allow_html=True)
                for index, step in enumerate(session['plan']):
                    st.checkbox(step, value=False, key=f"step_{index}_{session['session_id']}")
                st.markdown("</div>", unsafe_allow_html=True)
                
            # 5. Risks and Mitigations Table
            st.markdown("### ⚠️ Risk & Mitigation Matrix")
            for r in session['risks']:
                parts = r.split("Mitigation:") if "Mitigation:" in r else r.split("mitigation:")
                risk_name = parts[0].strip().replace("• ", "").replace("- ", "")
                mit_name = parts[1].strip() if len(parts) > 1 else "Formulate continuous technical assessment checklists."
                st.markdown(f"""
                <div style="background-color: rgba(239, 68, 68, 0.05); border: 1px solid rgba(239, 68, 68, 0.1); border-radius: 8px; padding: 12px; margin-bottom: 10px;">
                    <span style="color: #EF4444; font-weight: bold;">⚠️ RISK:</span> {risk_name}<br/>
                    <span style="color: #10B981; font-weight: bold;">🛡️ MITIGATION:</span> {mit_name}
                </div>
                """, unsafe_allow_html=True)
                
            st.write("")
            
            # 6. Specialist Debates (Accordions)
            st.markdown("### 🏛️ Detailed Specialist Arguments")
            for resp in responses:
                agent_name = resp["agent_name"]
                if agent_name == "CEO":
                    continue
                color_map = {
                    "CFO": "orange",
                    "CTO": "green",
                    "CMO": "violet",
                    "COO": "red",
                    "RiskOfficer": "red"
                }
                color = color_map.get(agent_name, "blue")
                
                with st.expander(f"💬 View Detailed {agent_name} Arguments"):
                    st.markdown(f"""
                    <div style="font-family: monospace; white-space: pre-wrap; color: #CBD5E0; line-height: 1.5; padding: 10px; background-color: rgba(15, 23, 42, 0.4); border-radius: 6px;">
                        {resp['response_text']}
                    </div>
                    """, unsafe_allow_html=True)
                    
        else:
            st.error("Failed to load session details from the database.")
    except Exception as e:
        st.error(f"Error connecting to backend API: {str(e)}")

# Clear session active analysis state on load if thread complete
if st.session_state.active_analysis:
    st.session_state.active_analysis = False
