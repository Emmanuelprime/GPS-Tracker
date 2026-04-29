from flask import Flask, jsonify, render_template, request
from flask_sock import Sock
import json
import sqlite3

app = Flask(__name__)
sock = Sock(app)

# Database path
DB_PATH = 'gps_data.db'

# Initialize database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gps_data (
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
        )
    ''')
    
    # Create index for faster queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_timestamp ON gps_data(timestamp DESC)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_device_id ON gps_data(device_id)
    ''')
    
    conn.commit()
    conn.close()

# Save GPS data to database
def save_gps_data(data):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO gps_data (
                device_id, lat, lon, location_valid,
                hour, minute, second, centisecond, time_valid,
                day, month, year, date_valid,
                speed_kmph, speed_mps, course_deg,
                altitude_m, satellites, hdop
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('device_id', ''),
            data['location']['lat'],
            data['location']['lon'],
            int(data['location']['valid']),
            data['time']['hour'],
            data['time']['minute'],
            data['time']['second'],
            data['time']['centisecond'],
            int(data['time']['valid']),
            data['date']['day'],
            data['date']['month'],
            data['date']['year'],
            int(data['date']['valid']),
            data['motion']['speed_kmph'],
            data['motion']['speed_mps'],
            data['motion']['course_deg'],
            data['altitude_m'],
            data['satellites'],
            data['hdop']
        ))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database error: {e}")
        return False

# Initialize database on startup
init_db()


# store latest GPS data in memory
latest_data = {
    "device_id": "",
    "location": {
        "lat": 0.0,
        "lon": 0.0,
        "valid": False
    },
    "time": {
        "hour": 0,
        "minute": 0,
        "second": 0,
        "centisecond": 0,
        "valid": False
    },
    "date": {
        "day": 0,
        "month": 0,
        "year": 0,
        "valid": False
    },
    "motion": {
        "speed_kmph": 0.0,
        "speed_mps": 0.0,
        "course_deg": 0.0
    },
    "altitude_m": 0.0,
    "satellites": 0,
    "hdop": -1
}

web_clients = []

@sock.route('/ws/gps')
def gps_socket(ws):
    global latest_data

    while True:
        data = ws.receive()

        if data:
            try:
                payload = json.loads(data)
                
                # Store all the data ESP32 is sending
                latest_data = payload
                
                # Save to database
                save_gps_data(payload)

                print("Updated:", latest_data)

                for client in web_clients:
                    try:
                        client.send(json.dumps(latest_data))
                    except:
                        pass

            except Exception as e:
                print("Error parsing:", e)

@sock.route('/ws/live')
def live_socket(ws):
    web_clients.append(ws)
    try:
        ws.send(json.dumps(latest_data))
        while True:
            ws.receive()
    finally:
        web_clients.remove(ws)

@app.route('/latest')
def get_latest():
    return jsonify(latest_data)

# ================= HISTORICAL DATA ENDPOINTS =================
@app.route('/api/history')
def get_history():
    """Get GPS history with optional filters"""
    device_id = request.args.get('device_id')
    limit = request.args.get('limit', 1000, type=int)
    hours = request.args.get('hours', type=int)  # Last N hours
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = 'SELECT * FROM gps_data WHERE 1=1'
    params = []
    
    if device_id:
        query += ' AND device_id = ?'
        params.append(device_id)
    
    if hours:
        query += " AND timestamp >= datetime('now', '-' || ? || ' hours')"
        params.append(hours)
    
    query += ' ORDER BY timestamp DESC LIMIT ?'
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    # Convert to list of dicts
    history = [dict(row) for row in rows]
    return jsonify(history)

@app.route('/api/route')
def get_route():
    """Get route coordinates for drawing trail on map"""
    device_id = request.args.get('device_id')
    hours = request.args.get('hours', 24, type=int)
    limit = request.args.get('limit', 500, type=int)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = '''
        SELECT lat, lon, speed_kmph, timestamp 
        FROM gps_data 
        WHERE location_valid = 1
    '''
    params = []
    
    if device_id:
        query += ' AND device_id = ?'
        params.append(device_id)
    
    query += " AND timestamp >= datetime('now', '-' || ? || ' hours')"
    params.append(hours)
    
    query += ' ORDER BY timestamp ASC LIMIT ?'
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    route = [{"lat": row[0], "lon": row[1], "speed": row[2], "time": row[3]} for row in rows]
    return jsonify(route)

@app.route('/api/stats')
def get_stats():
    """Get statistics about GPS data"""
    device_id = request.args.get('device_id')
    hours = request.args.get('hours', 24, type=int)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query = '''
        SELECT 
            COUNT(*) as total_points,
            AVG(speed_kmph) as avg_speed,
            MAX(speed_kmph) as max_speed,
            AVG(altitude_m) as avg_altitude,
            AVG(satellites) as avg_satellites,
            MIN(timestamp) as first_point,
            MAX(timestamp) as last_point
        FROM gps_data
        WHERE location_valid = 1
    '''
    params = []
    
    if device_id:
        query += ' AND device_id = ?'
        params.append(device_id)
    
    query += " AND timestamp >= datetime('now', '-' || ? || ' hours')"
    params.append(hours)
    
    cursor.execute(query, params)
    row = cursor.fetchone()
    conn.close()
    
    stats = {
        "total_points": row[0],
        "avg_speed": round(row[1], 2) if row[1] else 0,
        "max_speed": round(row[2], 2) if row[2] else 0,
        "avg_altitude": round(row[3], 2) if row[3] else 0,
        "avg_satellites": round(row[4], 1) if row[4] else 0,
        "first_point": row[5],
        "last_point": row[6]
    }
    
    return jsonify(stats)

@app.route('/')
def map_view():
    return render_template('map.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)