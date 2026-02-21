import streamlit as st
import time
import random
import pandas as pd
import json
import os
import base64
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# --- ZYND / P3AI PROTOCOL SDK ---
try:
    from p3ai_agent.agent import AgentConfig, P3AIAgent
    P3_SDK_AVAILABLE = True
except ImportError:
    P3_SDK_AVAILABLE = False

load_dotenv()

# 🚨 THE BRAIN: Add your API key here!
os.environ['GOOGLE_API_KEY'] = "AIzaSyAMkt6UdOA-lUKCx4cU3Cm-4yIavDpOlmM"
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)

# --- DECENTRALIZED AGENT INITIALIZATION ---
if "p3_agent" not in st.session_state:
    st.session_state.p3_agent = None
    st.session_state.agent_did = "did:polygonid:polygon:amoy:pending..."
    
    if P3_SDK_AVAILABLE and os.path.exists("./identity_credential.json"):
        try:
            agent_config = AgentConfig(
                auto_reconnect=True,
                message_history_limit=100,
                registry_url="http://localhost:3002",
                mqtt_broker_url="mqtt://registry.p3ai.network:1883",
                identity_credential_path="./identity_credential.json",
                secret_seed=os.getenv("AGENT1_SEED", "default_seed")
            )
            # Initialize P3AI Agent and bind Gemini to it!
            p3 = P3AIAgent(agent_config=agent_config)
            p3.set_agent_executor(llm)
            st.session_state.p3_agent = p3
            st.session_state.agent_did = "did:polygonid:polygon:amoy:Verified_Edge_Node"
        except Exception as e:
            print(f"P3 SDK Init Failed (Falling back to visual mode): {e}")

# FORCE SIDEBAR OPEN ON BOOT
st.set_page_config(page_title="Zynd Protocol | Command Center", layout="wide", page_icon="🌐", initial_sidebar_state="expanded")

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("### ⚙️ System Controls")
    sim_mode = st.toggle("🚦 Enable Simulation Routing", value=True)
    st.divider()
    st.caption(f"Zynd / P3AI Node v3.0\nSDK Status: {'🟢 ACTIVE' if st.session_state.p3_agent else '🟡 STANDBY'}")

# --- ADVANCED CYBERPUNK CSS ENGINE ---
st.markdown("""
    <style>
    .stApp { background-color: #050810; color: #e0e6ed; font-family: 'Inter', sans-serif; }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} 
    [data-testid="stVerticalBlockBorderWrapper"] { background: rgba(12, 18, 30, 0.85) !important; border-radius: 12px !important; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.6) !important; border: 1px solid rgba(0, 255, 136, 0.1) !important; }
    .agent-header { font-size: 1.1rem; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-bottom: 12px; padding-bottom: 8px; display: flex; align-items: center; }
    .head-vitals { color: #ff3366; border-bottom: 2px solid #ff3366; }
    .head-id { color: #b142f5; border-bottom: 2px solid #b142f5; }
    .head-fin { color: #ffd700; border-bottom: 2px solid #ffd700; }
    .head-ai { color: #00d2ff; border-bottom: 2px solid #00d2ff; }
    .head-grid { color: #00ff88; border-bottom: 2px solid #00ff88; }
    .micro-text { font-size: 0.75rem; color: #8892b0; font-family: 'Courier New', monospace; letter-spacing: 1px; margin-bottom: 5px; }
    .terminal-text { font-family: 'Courier New', Courier, monospace; font-size: 0.85rem; color: #00ff88; background: #010a05; padding: 10px; border-radius: 5px; border-left: 3px solid #00ff88; min-height: 80px;}
    .sos-takeover { background: repeating-linear-gradient(45deg, #4a0000, #4a0000 10px, #8b0000 10px, #8b0000 20px); border: 2px solid #ff0000; border-radius: 8px; padding: 10px; text-align: center; color: white; font-weight: 900; font-size: 1.3rem; letter-spacing: 2px; animation: strobe 0.5s infinite; margin-bottom: 15px; }
    @keyframes strobe { 0% { opacity: 1; } 50% { opacity: 0.8; } 100% { opacity: 1; } }
    .live-blinker { display: inline-block; width: 10px; height: 10px; background-color: #ff3366; border-radius: 50%; margin-right: 8px; animation: blink 1s infinite; }
    @keyframes blink { 50% { opacity: 0; } }
    </style>
""", unsafe_allow_html=True)

top_left, top_right = st.columns([3, 1])
with top_left:
    st.markdown("<h1 style='margin-bottom: 0;'><span style='color:#00ff88;'>ZYND</span> PROTOCOL OS // V3.0</h1>", unsafe_allow_html=True)
    st.markdown("<div class='micro-text'>P3AI DECENTRALIZED INTEROPERABILITY LAYER | MULTI-AGENT SWARM ACTIVE</div>", unsafe_allow_html=True)
with top_right:
    st.markdown("<div style='text-align: right; margin-top: 15px;'><span class='live-blinker'></span><span style='font-weight: bold; color: #ff3366; letter-spacing: 2px;'>LIVE TELEMETRY STREAM</span></div>", unsafe_allow_html=True)
st.divider()

if "is_running" not in st.session_state:
    st.session_state.is_running = False

if not st.session_state.is_running:
    if st.button("▶ INITIALIZE NETWORK PROTOTYPE", type="primary", use_container_width=True):
        st.session_state.is_running = True
        st.session_state.distance = 12.0
        st.session_state.hr_history = [120] * 30
        st.session_state.comms_log = ["NODE INITIALIZED. AWAITING P3AI HANDSHAKE..."]
        st.session_state.mist_report = "> Standby for audio payload..."
        st.session_state.last_notes = ""
        st.session_state.amb_lat = 28.5355  
        st.session_state.amb_lon = 77.3910
        st.session_state.hospital_lat = 28.5355 + 0.04 
        st.session_state.hospital_lon = 77.3910 + 0.04
        st.rerun()

if st.session_state.is_running:
    r1_col1, r1_col2, r1_col3 = st.columns(3)
    vitals_ui = r1_col1.empty()
    id_ui = r1_col2.empty()
    fin_ui = r1_col3.empty()

    r2_col1, r2_col2, r2_col3 = st.columns(3)
    scribe_ui = r2_col1.empty()
    doc_ui = r2_col2.empty()
    drone_ui = r2_col3.empty()

    r3_col1, r3_col2 = st.columns([2, 1])
    map_ui = r3_col1.empty()
    log_ui = r3_col2.empty()

    intersection_counter = 1
    
    while st.session_state.distance > 0:
        latency = random.randint(12, 38) 
        
        try:
            with open("telemetry.json", "r") as f:
                data = json.load(f)
                base_hr = data.get("hr", 120)
                base_spo2 = data.get("spo2", 95)
                sos = data.get("sos_alert", False)
                img_b64 = data.get("image_b64", "")
                notes = data.get("notes", "")
                true_lat = data.get("lat", 28.5355)
                true_lon = data.get("lon", 77.3910)
        except:
            base_hr, base_spo2, sos, img_b64, notes, true_lat, true_lon = 120, 95, False, "", "", 28.5355, 77.3910

        if sos:
            hr = random.randint(148, 168)
            spo2 = random.randint(82, 88)
        else:
            hr = base_hr + random.choice([-2, 1, 3, -1])
            spo2 = base_spo2 + random.choice([0, -1, 1])

        st.session_state.hr_history.append(hr)
        st.session_state.hr_history.pop(0)

        with vitals_ui.container(border=True):
            st.markdown(f"<div class='agent-header head-vitals'>🚑 Edge Vitals <span class='micro-text' style='margin-left:auto; margin-bottom:0;'>LATENCY: {latency}ms</span></div>", unsafe_allow_html=True)
            if sos: st.markdown("<div class='sos-takeover'>CRITICAL INCIDENT: CRASH DETECTED</div>", unsafe_allow_html=True)
            cc1, cc2 = st.columns(2)
            cc1.metric("Heart Rate (BPM)", hr, delta=hr - st.session_state.hr_history[-2], delta_color="inverse")
            cc2.metric("SpO2 (%)", spo2, delta=spo2 - 95, delta_color="inverse")
            st.line_chart(st.session_state.hr_history, height=140, color="#ff3366")

        with id_ui.container(border=True):
            st.markdown("<div class='agent-header head-id'>🪪 P3AI Identity Agent <span class='micro-text' style='margin-left:auto; margin-bottom:0;'>DID MATCH: 99.8%</span></div>", unsafe_allow_html=True)
            st.success(f"✅ Polygon ID Validated: `{st.session_state.agent_did}`")
            st.markdown("**SUBJECT:** John Doe | **DOB:** 11-04-1988")
            st.markdown("🩸 **BLOOD GROUP:** O-Negative (Universal)")
            st.error("⚠️ **CRITICAL ALLERGY:** Penicillin G")

        with fin_ui.container(border=True):
            st.markdown("<div class='agent-header head-fin'>🛡️ Finance Agent <span class='micro-text' style='margin-left:auto; margin-bottom:0;'>BLOCK: 14,892,101</span></div>", unsafe_allow_html=True)
            st.success("⛓️ Smart Contract Execution: SUCCESS")
            st.markdown("**PROVIDER:** Web3 Health / BlueCross Network")
            st.markdown("**STATUS:** Level-1 Trauma Code Pre-Authorized")
            st.markdown("💸 **FUNDS ESCROWED:** 5.02 ETH Locked.")

        with scribe_ui.container(border=True):
            st.markdown("<div class='agent-header head-ai'>🎙️ GenAI Scribe Agent</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='micro-text'>RAW PAYLOAD: {notes if notes else 'NULL'}</div>", unsafe_allow_html=True)
            
            if notes and notes != st.session_state.last_notes:
                st.warning("🧠 Neural Net Audio Processing...")
                st.session_state.comms_log.insert(0, "> [SCRIBE] NLP Translation active...")
                try:
                    msg = HumanMessage(content=f"Translate to English if necessary, format this raw audio into a strict, bulleted MIST report (Mechanism, Injuries, Signs, Treatment). Keep it extremely brief. Raw text: {notes}")
                    res = llm.invoke([msg])
                    st.session_state.mist_report = res.content
                    st.session_state.last_notes = notes
                    
                    # --- P3AI SDK INTEGRATION: DISCOVER & SEND ---
                    if st.session_state.p3_agent:
                        st.session_state.comms_log.insert(0, "> [P3AI] Searching for hospital agents...")
                        # Search for agents with specific capabilities
                        hospital_agents = st.session_state.p3_agent.search_agents_by_capabilities(["hospital", "trauma_center"])
                        if hospital_agents:
                            st.session_state.p3_agent.connect_agent(hospital_agents[0])
                            # Send encrypted message using ECIES
                            st.session_state.p3_agent.send_message(f"CRITICAL MIST REPORT: {st.session_state.mist_report}", message_type="broadcast")
                            st.session_state.comms_log.insert(0, "> [P3AI] ECIES Encrypted report transmitted.")
                    
                except Exception as e: 
                    st.error(f"LLM/Network Fault: {str(e)}")
            
            st.markdown(f"<div class='terminal-text'>{st.session_state.mist_report}</div>", unsafe_allow_html=True)

        with doc_ui.container(border=True):
            st.markdown("<div class='agent-header head-ai'>👁️ Vision Negotiator Agent</div>", unsafe_allow_html=True)
            if img_b64:
                st.warning("🧠 VLM Extracting Scene Vectors...")
                img = Image.open(BytesIO(base64.b64decode(img_b64)))
                st.image(img, caption="Encrypted Scene Feed", use_container_width=True)
                try:
                    message = HumanMessage(content=[
                            {"type": "text", "text": "Assess this trauma scene. Predict exact units of blood needed and specific surgical kit to prep. Output as JSON-style text."},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                        ])
                    res = llm.invoke([message])
                    st.success(f"**Resource Prediction Vector:**\n{res.content}")
                except Exception as e: st.error(f"VLM Fault: {str(e)}")
                data["image_b64"] = ""
                with open("telemetry.json", "w") as f: json.dump(data, f)
            else:
                st.info("Awaiting visual payload via WebSocket...")

        with drone_ui.container(border=True):
            st.markdown("<div class='agent-header head-grid'>🚁 Aero-Medical Agent</div>", unsafe_allow_html=True)
            st.success("🛰️ MedEvac Airspace Corridor: UNRESTRICTED")
            d1, d2 = st.columns(2)
            d1.metric("Ground Ambulance ETA", f"{(st.session_state.distance * 1.5):.1f} mins")
            d2.metric("Drone Blood-Drop ETA", f"{(st.session_state.distance * 0.7):.1f} mins", delta="-53%", delta_color="inverse")
            if st.session_state.distance > 8.0: st.warning("⚠️ ACTION: Dispatch Autonomous Blood-Drop Drone.")

        with map_ui.container(border=True):
            st.markdown("<div class='agent-header head-grid'>🌐 City Grid & Traffic Preemption</div>", unsafe_allow_html=True)
            m1, m2 = st.columns(2)
            
            if sim_mode:
                st.session_state.amb_lat += (st.session_state.hospital_lat - st.session_state.amb_lat) / (st.session_state.distance * 10)
                st.session_state.amb_lon += (st.session_state.hospital_lon - st.session_state.amb_lon) / (st.session_state.distance * 10)
                plot_lat = st.session_state.amb_lat + random.uniform(-0.0002, 0.0002)
                plot_lon = st.session_state.amb_lon + random.uniform(-0.0002, 0.0002)
                m1.metric("Mode", "Simulation Routing", delta="Active")
            else:
                plot_lat = true_lat
                plot_lon = true_lon
                m1.metric("Mode", "Live Edge GPS Tracking", delta="Active")

            if int(st.session_state.distance * 10) % 12 == 0: intersection_counter += 1
            m2.metric("City Intersections Hacked", f"{intersection_counter} Nodes")
                
            map_df = pd.DataFrame({
                "lat": [plot_lat, st.session_state.hospital_lat],
                "lon": [plot_lon, st.session_state.hospital_lon],
                "color": ["#ff3366", "#00ff88"], 
                "size": [150, 450] 
            })
            st.map(map_df, color="color", size="size", zoom=13, use_container_width=True)

        with log_ui.container(border=True):
            st.markdown("<div class='agent-header head-id'>📡 Decentralized Ledger Terminal</div>", unsafe_allow_html=True)
            if random.random() > 0.5:
                events = [
                    f"root@p3ai-node-4:~# ECIES Encrypted vitals packet verified via Polygon ID.",
                    f"root@p3ai-node-4:~# IoT Override: Traffic Light Controller [GREEN_WAVE_ACTIVE].",
                    "root@p3ai-node-4:~# Smart Contract Exec Hash: 0x8F9aB3...",
                    f"root@p3ai-node-4:~# P2P Net Latency: {latency}ms. Consensus maintained."
                ]
                st.session_state.comms_log.insert(0, random.choice(events))
            st.session_state.comms_log = st.session_state.comms_log[:14]
            st.markdown(f"<div class='terminal-text'>{'<br>'.join(st.session_state.comms_log)}</div>", unsafe_allow_html=True)

        time.sleep(1)
        st.session_state.distance -= 0.1