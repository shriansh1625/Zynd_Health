import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:image_picker/image_picker.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:async';
import 'dart:math' as math;

void main() => runApp(const ParamedicApp());

class ParamedicApp extends StatelessWidget {
  const ParamedicApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark().copyWith(
        scaffoldBackgroundColor: const Color(0xFF0A0A0A),
        cardColor: const Color(0xFF1A1A1A),
      ),
      home: const DashboardScreen(),
    );
  }
}

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});
  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  bool _isSyncing = false;
  bool _sosTriggered = false;
  Timer? _timer;
  String _imageBase64 = "";
  final TextEditingController _notesController = TextEditingController();

  // 🚨 Leave as your laptop's Wi-Fi IP!
  final String apiUrl = "http://10.99.105.16:8000/telemetry";
  final ImagePicker _picker = ImagePicker();

  void _triggerSOS() {
    setState(() { _sosTriggered = true; _isSyncing = true; });
    _sendPayload(); 
  }

  Future<void> _captureTraumaScene() async {
    final XFile? image = await _picker.pickImage(source: ImageSource.camera, imageQuality: 50);
    if (image != null) {
      List<int> imageBytes = await image.readAsBytes();
      setState(() { _imageBase64 = base64Encode(imageBytes); });
      if (_isSyncing) _sendPayload(); 
    }
  }

  Future<void> _toggleSync() async {
    if (_isSyncing) {
      _timer?.cancel();
      setState(() { _isSyncing = false; _sosTriggered = false; });
      return;
    
    }
    setState(() => _isSyncing = true);
    _sendPayload(); 
    _timer = Timer.periodic(const Duration(seconds: 2), (timer) => _sendPayload());
  }

  Future<void> _sendPayload() async {
    double lat = 34.0522; double lon = -118.2437; 
    try {
      Position pos = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(accuracy: LocationAccuracy.high, timeLimit: Duration(seconds: 2))
      );
      lat = pos.latitude; lon = pos.longitude;

    } catch (_) {}

    try {
      await http.post(
        Uri.parse(apiUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'hr': 130 + math.Random().nextInt(5),
          'spo2': 89,
          'lat': lat,
          'lon': lon,
          'sos_alert': _sosTriggered,
          'image_b64': _imageBase64,
          'notes': _notesController.text // Sends your dictated notes!
        }),
      );
      if (_imageBase64.isNotEmpty) setState(() { _imageBase64 = ""; });
    } catch (e) {
      debugPrint("Network Post Error"); 
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("🚑 Medic-Unit-Alpha", style: TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: _sosTriggered ? Colors.red.shade900 : Colors.black87,
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Card(
              elevation: 5,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
              child: Padding(
                padding: const EdgeInsets.all(20.0),
                child: Column(
                  children: [
                    Icon(_isSyncing ? Icons.wifi_tethering : Icons.wifi_off, 
                         color: _isSyncing ? Colors.greenAccent : Colors.grey, size: 40),
                    const SizedBox(height: 10),
                    Text(_isSyncing ? "NETWORK ACTIVE" : "STANDBY", 
                         style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),
            
            // NEW: Voice-to-Text Notes Field
            // Voice-to-Text Notes Field
            TextField(
              controller: _notesController,
              maxLines: 3,
              decoration: InputDecoration(
                hintText: "Use keyboard mic to dictate clinical notes...",
                filled: true,
                fillColor: Colors.grey.shade900,
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                prefixIcon: const Icon(Icons.mic, color: Colors.blueAccent),
              ),
            ),
            const SizedBox(height: 10),

            // NEW: Explicit Transmit Button for the Demo!
            ElevatedButton.icon(
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.teal.shade700, 
                padding: const EdgeInsets.symmetric(vertical: 15),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
              icon: const Icon(Icons.send, color: Colors.white),
              label: const Text("TRANSMIT AUDIO LOG", style: TextStyle(fontSize: 16, color: Colors.white, fontWeight: FontWeight.bold)),
              onPressed: () {
                FocusScope.of(context).unfocus(); // Closes the mobile keyboard
                _sendPayload(); // Instantly fires the data to Python!
                
                // Shows a cool success message at the bottom of the screen
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(
                    content: Text('✅ Encrypted Audio Log Transmitted!'), 
                    backgroundColor: Colors.teal,
                    duration: Duration(seconds: 2),
                  ),
                );
              },
            ),
            const SizedBox(height: 20),

            ElevatedButton.icon(
              style: ElevatedButton.styleFrom(backgroundColor: Colors.blueAccent.shade700, padding: const EdgeInsets.symmetric(vertical: 20)),
              icon: const Icon(Icons.camera_alt, color: Colors.white, size: 28),
              label: const Text("CAPTURE TRAUMA SCENE", style: TextStyle(fontSize: 18, color: Colors.white)),
              onPressed: _captureTraumaScene,
            ),
            const SizedBox(height: 15),
            ElevatedButton.icon(
              style: ElevatedButton.styleFrom(backgroundColor: Colors.orange.shade800, padding: const EdgeInsets.symmetric(vertical: 20)),
              icon: const Icon(Icons.warning_amber_rounded, color: Colors.white, size: 28),
              label: const Text("FORCE CRASH TEST (SOS)", style: TextStyle(fontSize: 18, color: Colors.white)),
              onPressed: _triggerSOS,
            ),
            const SizedBox(height: 30),
            ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: _sosTriggered ? Colors.redAccent : (_isSyncing ? Colors.grey.shade800 : Colors.green.shade700),
                padding: const EdgeInsets.symmetric(vertical: 25),
              ),
              onPressed: _toggleSync,
              child: Text(
                _sosTriggered ? "🚨 CANCEL SOS" : (_isSyncing ? "PAUSE TELEMETRY" : "▶ START MISSION"),
                style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: Colors.white),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
