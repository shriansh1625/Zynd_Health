# mock_data.py

# This simulates the data instantly pulled from the paramedic's tablet 
# the moment they arrive at the crash site.
INCIDENT_PAYLOAD = {
    "patient_id": "anon-7734",
    "condition": "Level 1 Trauma",
    "critical_needs": ["trauma_bay_status:open", "blood_o_neg_units:>2"],
    "eta_minutes": 12,
    "gps_coordinates": "34.0522, -118.2437"
}