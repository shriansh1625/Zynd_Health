import time
import json
from core_network import initialize_network
from mock_data import INCIDENT_PAYLOAD

class AmbulanceAgent:
    def __init__(self, did, network_node):
        self.did = did
        self.node = network_node

    def broadcast_request(self, payload):
        print(f"\n[Ambulance {self.did}] 🚨 BROADCASTING CRITICAL REQUEST:")
        print(f"   Patient: {payload['condition']} | ETA: {payload['eta_minutes']} mins")
        print(f"   Requirements: {payload['critical_needs']}")
        # In a full app, this sends an encrypted message to the Zynd network
        return payload

class HospitalAgent:
    def __init__(self, name, did, network_node):
        self.name = name
        self.did = did
        self.node = network_node

    def evaluate_request(self, request_payload):
        print(f"\n[{self.name} Agent] Evaluating request...")
        
        # 1. Fetch the hospital's current verified credentials (resources) from the network
        my_resources = self.node.get_credentials(self.did)
        
        # 2. Logic to evaluate if the hospital can accept the patient
        # We check if the trauma bay is open.
        trauma_status = my_resources.get("capabilities", {}).get("trauma_bay_status", "unknown")
        
        time.sleep(0.5) # Simulating network processing time
        
        if trauma_status == "open":
            print(f"   ✅ ACCEPT: We have an open trauma bay and resources. Handshake ready.")
            return True
        else:
            print(f"   ❌ REJECT: Trauma bay is currently {trauma_status}. Cannot accept.")
            return False

def run_golden_hour_simulation():
    print("=== STARTING GOLDEN HOUR SIMULATION ===\n")
    
    # 1. Boot up the network and get our agent identities
    node, amb_did, hosp_a_did, hosp_b_did = initialize_network()
    
    # 2. Instantiate our Agents
    ambulance = AmbulanceAgent(did=amb_did.did, network_node=node)
    hospital_a = HospitalAgent(name="Hospital A", did=hosp_a_did.did, network_node=node)
    hospital_b = HospitalAgent(name="Hospital B", did=hosp_b_did.did, network_node=node)
    
    time.sleep(1)
    
    # 3. The Incident Occurs
    print("\n--- T+0.0s: Incident Triggered ---")
    request = ambulance.broadcast_request(INCIDENT_PAYLOAD)
    
    # 4. Hospitals evaluate in parallel (simulated sequentially here for clarity)
    print("\n--- T+1.2s: Agents Negotiating ---")
    
    hosp_a_response = hospital_a.evaluate_request(request)
    hosp_b_response = hospital_b.evaluate_request(request)
    
    print("\n--- T+2.5s: Network Consensus Reached ---")
    if hosp_b_response:
        print(f"🔒 Secure Zynd Handshake completed between Ambulance and Hospital B.")
        print(f"📡 Syncing patient vitals to Hospital B dashboard...")
    
    print("\n=== SIMULATION COMPLETE ===")

if __name__ == "__main__":
    run_golden_hour_simulation()