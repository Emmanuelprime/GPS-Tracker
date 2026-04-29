# 📍 Real-Time GPS Tracker

A real-time GPS tracking system built with ESP32, Python Flask, and WebSockets. Track location, speed, altitude, and view historical routes on an interactive map.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Arduino](https://img.shields.io/badge/arduino-ESP32-green.svg)

![GPS Tracker Screenshot](images/image1.png)

## ✨ Features

### 🗺️ Live Tracking
- **Real-time location updates** via WebSockets
- **Interactive map** with OpenStreetMap tiles
- **Live marker** showing current GPS position
- **Auto-centering** on first GPS fix

### 📊 Data Visualization
- **Historical route trail** showing past 24 hours of movement
- **Live statistics panel** with trip metrics
- **Detailed GPS info** including satellites, HDOP, altitude
- **Speed and course tracking**

### 💾 Data Persistence
- **SQLite database** storing all GPS data
- **Historical queries** with time-based filtering
- **REST API** for data access and analysis
- **Trip statistics** and analytics

### 📡 Hardware
- **ESP32 microcontroller** with WiFi
- **GPS module** (NEO-6M or similar with UART)
- **TinyGPS++** library for GPS parsing
- **WebSocket client** for real-time data transmission

## 🛠️ Hardware Requirements

- **ESP32 Development Board**
- **GPS Module** (NEO-6M, NEO-7M, or compatible)
- **Connecting wires**
- **Power supply** (USB or battery)

### Wiring Diagram

```
GPS Module    →    ESP32
---------------------------------
VCC           →    3.3V or 5V
GND           →    GND
TX            →    GPIO 16 (RX2)
RX            →    GPIO 17 (TX2)
```

## 📦 Software Requirements

### Server (Python)
```
Python 3.8+
Flask
Flask-Sock
sqlite3 (built-in)
```

### ESP32 (Arduino)
```
Arduino IDE or PlatformIO
TinyGPS++ library
ArduinoJson library
WebSocketsClient library
WiFi library (built-in)
```

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Emmanuelprime/GPS-Tracker.git
cd GPS-Tracker
```

### 2. Install Python Dependencies
```bash
pip install flask flask-sock
```

### 3. Configure ESP32

Edit `pull_and_send_gps_data/pull_and_send_gps_data.ino`:

```cpp
// Update with your WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Update with your server IP address
const char* websocket_server = "192.168.0.101";  // Change to your PC's IP
```

**Find your PC's IP address:**
- **Windows:** `ipconfig` in Command Prompt
- **Linux/Mac:** `ifconfig` or `ip addr`

### 4. Upload to ESP32

1. Open `pull_and_send_gps_data.ino` in Arduino IDE
2. Install required libraries via Library Manager:
   - TinyGPS++
   - ArduinoJson
   - WebSocketsClient
3. Select your ESP32 board and COM port
4. Upload the sketch

### 5. Start the Server

```bash
python main.py
```

Server will start on `http://0.0.0.0:8000`

### 6. Access the Web Interface

Open your browser and navigate to:
```
http://localhost:8000
```

Or from another device on the same network:
```
http://YOUR_SERVER_IP:8000
```

## 📖 Usage

### Web Interface

Once the server is running and ESP32 is connected:

1. **View Live Location** - The map shows the current GPS position
2. **Route Trail** - Blue line shows historical movement (last 24 hours)
3. **Statistics Panel** - Top-right corner displays trip metrics
4. **Marker Popup** - Click the marker for detailed GPS information

### REST API Endpoints

#### Get Latest GPS Data
```bash
GET /latest
```

#### Get Historical Data
```bash
GET /api/history?hours=12&limit=100
```
Parameters:
- `hours` - Number of hours to look back
- `limit` - Maximum number of points
- `device_id` - Filter by specific device

#### Get Route Coordinates
```bash
GET /api/route?hours=24&limit=500
```

#### Get Trip Statistics
```bash
GET /api/stats?hours=24
```

Returns:
```json
{
  "total_points": 1523,
  "avg_speed": 45.3,
  "max_speed": 87.6,
  "avg_altitude": 234.5,
  "avg_satellites": 8.2,
  "first_point": "2026-04-29 08:15:23",
  "last_point": "2026-04-29 14:32:45"
}
```

## 📂 Project Structure

```
GPS-Tracker/
├── main.py                          # Flask server
├── gps_data.db                      # SQLite database (auto-created)
├── templates/
│   └── map.html                     # Web interface
├── pull_and_send_gps_data/
│   └── pull_and_send_gps_data.ino  # ESP32 firmware
└── README.md
```

## 🔧 Configuration

### Change Server Port

Edit `main.py`:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)  # Change port here
```

### Adjust Data Retention

Modify query parameters in `map.html`:
```javascript
// Change hours to adjust trail length
fetch('/api/route?hours=24&limit=500')
```

### GPS Update Rate

The ESP32 sends updates whenever GPS location changes. To throttle updates, add a delay in the Arduino loop:
```cpp
void loop() {
  // ... existing code ...
  delay(1000);  // Update every 1 second
}
```

## 📊 Database Schema

```sql
CREATE TABLE gps_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    device_id TEXT,
    lat REAL,
    lon REAL,
    location_valid INTEGER,
    hour INTEGER,
    minute INTEGER,
    second INTEGER,
    centisecond INTEGER,
    time_valid INTEGER,
    day INTEGER,
    month INTEGER,
    year INTEGER,
    date_valid INTEGER,
    speed_kmph REAL,
    speed_mps REAL,
    course_deg REAL,
    altitude_m REAL,
    satellites INTEGER,
    hdop REAL
);
```

## 🐛 Troubleshooting

### ESP32 Not Connecting
- Verify WiFi credentials are correct
- Check server IP address matches your PC
- Ensure ESP32 and server are on the same network
- Check firewall isn't blocking port 8000

### No GPS Fix
- Ensure GPS module has clear view of sky
- Wait 30-60 seconds for initial GPS fix (cold start)
- Check GPS module wiring
- Verify GPS TX → ESP32 RX2 (GPIO 16)

### Map Not Loading
- Check browser console for errors (F12)
- Verify server is running on port 8000
- Check WebSocket connection in browser DevTools

### Database Errors
- Ensure write permissions in project directory
- Delete `gps_data.db` to reset database
- Check Python sqlite3 module is available

## 🚀 Future Enhancements

- [ ] Follow mode toggle button
- [ ] Geofencing with alerts
- [ ] Multiple device support
- [ ] Data export (GPX, CSV)
- [ ] Speed alerts
- [ ] Dark mode
- [ ] Trip sessions with auto-detection
- [ ] Route playback with timeline
- [ ] Mobile app
- [ ] User authentication

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

**Your Name**
- GitHub: [@Emmanuelprime](https://github.com/Emmanuelprime)

## 🙏 Acknowledgments

- [TinyGPS++](https://github.com/mikalhart/TinyGPSPlus) by Mikal Hart
- [Flask-Sock](https://github.com/miguelgrinberg/flask-sock) by Miguel Grinberg
- [Leaflet](https://leafletjs.com/) for mapping
- [OpenStreetMap](https://www.openstreetmap.org/) for map tiles

## 📸 Screenshots

### Live Tracking Interface
![GPS Tracker Web Interface](images/image1.png)

The web interface shows:
- Real-time GPS location marker
- Historical route trail (blue line)
- Live statistics panel with trip metrics
- Interactive map with zoom and pan controls

---

⭐ If you find this project helpful, please give it a star!
