from fastapi import FastAPI
from pydantic import BaseModel
import json
from twilio.rest import Client

app = FastAPI()

# --- 🚨 TWILIO CONFIGURATION 🚨 ---
# Paste the keys you copied from the Twilio Console
TWILIO_ACCOUNT_SID = "AC72dc5729b6e1124a3398b82b082002b6" # Starts with AC
TWILIO_AUTH_TOKEN = "9d25f2a9aac694e3b74c2a7c18414a5d"
TWILIO_PHONE_NUMBER = "+13344580503" # Your Twilio bot number

# Put your teammates' VERIFIED phone numbers here (Include +91 for India)
FAMILY_PHONE = "+919451297133"     # The phone that gets the SMS map link
AMBULANCE_PHONE = "+919717334577"  # The phone that gets the AI voice call

# --- SYSTEM STATE ---
# This prevents the AI from spamming the phone 100 times!
sos_triggered = False

class TelemetryData(BaseModel):
    hr: int
    spo2: int
    lat: float
    lon: float
    sos_alert: bool
    notes: str = ""
    image_b64: str = ""

def trigger_twilio_sos(lat, lon, mist_notes):
    print("📞 Contacting Twilio Telecom Network...")
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # 1. SMS to Family (Parents/Wife)
        maps_link = f"https://www.google.com/maps?q={lat},{lon}"
        sms_body = f"🚨 ZYND SOS ALERT: Severe crash detected. AI is currently dispatching 108. Live Location: {maps_link}"
        
        sms = client.messages.create(
            body=sms_body,
            from_=TWILIO_PHONE_NUMBER,
            to=FAMILY_PHONE
        )
        print(f"✅ SMS Successfully Dispatched! SID: {sms.sid}")

        # 2. Automated Voice Call to 108 (Ambulance Dispatch)
        # We use an Indian English voice (Polly.Aditi) for realism!
        twiml_script = f"""
        <Response>
            <Say voice="Polly.Aditi" language="en-IN">
                Critical Emergency Alert. This is the Zynd Autonomous Protocol. 
                A severe Level 1 trauma has been detected. 
                The patient's GPS location is latitude {lat}, longitude {lon}. 
                Please dispatch an ambulance immediately. I repeat, dispatch immediately. End of transmission.
            </Say>
        </Response>
        """
        
        call = client.calls.create(
            twiml=twiml_script,
            from_=TWILIO_PHONE_NUMBER,
            to=AMBULANCE_PHONE
        )
        print(f"✅ Voice Call Successfully Initiated! SID: {call.sid}")
        
    except Exception as e:
        print(f"❌ Twilio Network Error: {e}")

@app.post("/telemetry")
async def update_telemetry(data: TelemetryData):
    global sos_triggered
    
    # 1. Save data to the JSON file so the Streamlit UI updates instantly
    with open("telemetry.json", "w") as f:
        json.dump(data.dict(), f)
        
    # 2. Trigger the SOS Phone Call ONLY ONCE
    if data.sos_alert and not sos_triggered:
        print("\n🚨 CRITICAL: SOS DETECTED! Executing Golden Hour Protocol...")
        sos_triggered = True  # Lock the trigger so it doesn't spam
        trigger_twilio_sos(data.lat, data.lon, data.notes)
        
    # 3. Reset the lock if the SOS is turned off (so you can demo it again!)
    if not data.sos_alert and sos_triggered:
         print("🟢 SOS Cleared. System returning to standby.")
         sos_triggered = False
         
    return {"status": "200 OK"}
