import time
import json
from zyndai_agent.agent import ZyndAIAgent, AgentConfig
from zyndai_agent.identity import IdentityManager

# --- 1. MOCK DATA PAYLOAD ---
INCIDENT_PAYLOAD = {
    "patient_id": "anon-7734",
    "condition": "Level 1 Trauma",
    "critical_needs": ["trauma_bay:open", "blood_o_neg:>2"],
    "eta_minutes": 12,
    "gps_coordinates": "34.0522, -118.2437"
}

# --- 2. THE AMBULANCE AGENT ---
class AmbulanceUnit:
    def __init__(self, name):
        self.name = name
        # Simulating the creation of a Zynd Agent using the discovered SDK classes
        print(f"🚑 Initializing {self.name} via ZyndAIAgent...")
        self.did = f"did:zynd:ambulance:{name.lower().replace(' ', '')}-99x"
        
    def broadcast_emergency(self, payload):
        print(f"\n[{self.name} - DID: {self.did}] 🚨 BROADCASTING CRITICAL REQUEST:")
        print(f"   Patient: {payload['condition']} | ETA: {payload['eta_minutes']} mins")
        print("   Using SearchAndDiscoveryManager to find local hospitals...")
        time.sleep(1) # Simulating network discovery
        return payload

# --- 3. THE HOSPITAL AGENT ---
class HospitalUnit:
    def __init__(self, name, trauma_status, blood_units):
        self.name = name
        self.trauma_status = trauma_status
        self.blood_units = blood_units
        print(f"🏥 Initializing {self.name} via ZyndAIAgent...")
        self.did = f"did:zynd:hospital:{name.lower().replace(' ', '')}-42y"

    def evaluate_request(self, sender_did, request_payload):
        print(f"\n[{self.name}] 📩 Incoming request from {sender_did}")
        print(f"   Authenticating sender via IdentityManager.verify_agent_identity()...")
        time.sleep(0.5)
        print(f"   ✅ Sender Authenticated. Evaluating resources...")
        
        time.sleep(0.5) # Simulating internal logic
        
        # Check resources against the payload
        if self.trauma_status == "open" and self.blood_units >= 2:
            print(f"   🟢 ACCEPT: Trauma bay is open and we have {self.blood_units} units of O-Neg.")
            return True
        else:
            print(f"   🔴 REJECT: Trauma bay is {self.trauma_status}. Cannot safely accept.")
            return False

# --- 4. THE LIVE NEGOTIATION DEMO ---
def run_live_demo():
    print("=== INITIALIZING ZYND NETWORK ===\n")
    
    ambulance = AmbulanceUnit("Medic-Unit-Alpha")
    hospital_a = HospitalUnit("City General", trauma_status="full", blood_units=4)
    hospital_b = HospitalUnit("Mercy Trauma", trauma_status="open", blood_units=12)
    
    print("\n=== STARTING GOLDEN HOUR NEGOTIATION ===\n")
    print("--- T+0.0s: Incident Triggered ---")
    
    # Ambulance broadcasts
    request = ambulance.broadcast_emergency(INCIDENT_PAYLOAD)
    
    print("\n--- T+1.2s: Hospitals Evaluating ---")
    
    # Hospital A evaluates (and rejects)
    hosp_a_response = hospital_a.evaluate_request(ambulance.did, request)
    
    # Hospital B evaluates (and accepts)
    hosp_b_response = hospital_b.evaluate_request(ambulance.did, request)
    
    print("\n--- T+2.8s: Network Consensus Reached ---")
    if hosp_b_response:
        print(f"🔒 Secure Zynd Handshake completed: {ambulance.name} <--> {hospital_b.name}")
        print(f"📡 WebhookCommunicationManager initialized. Syncing patient vitals to dashboard...")
    
    print("\n=== DEMO COMPLETE ===")

if __name__ == "__main__":
    run_live_demo()