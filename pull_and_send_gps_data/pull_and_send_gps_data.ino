#include <WiFi.h>
#include <WebSocketsClient.h>
#include <TinyGPS++.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

const char* websocket_server = "192.168.0.101";
const int websocket_port = 8000;
const char* websocket_path = "/ws/gps";

WebSocketsClient webSocket;
TinyGPSPlus gps;
HardwareSerial gpsSerial(2);

void setup() {
  Serial.begin(115200);
  gpsSerial.begin(9600, SERIAL_8N1, 16, 17);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }

  webSocket.begin(websocket_server, websocket_port, websocket_path);
  webSocket.setReconnectInterval(3000);
}

void loop() {
  webSocket.loop();

  while (gpsSerial.available()) {
    gps.encode(gpsSerial.read());
  }

  if (gps.location.isUpdated()) {
    StaticJsonDocument<512> doc;

    doc["device_id"] = "esp32_01";

    // -------- location --------
    JsonObject location = doc.createNestedObject("location");
    location["lat"] = gps.location.lat();
    location["lon"] = gps.location.lng();
    location["valid"] = gps.location.isValid();

    // -------- time --------
    JsonObject time = doc.createNestedObject("time");
    time["hour"] = gps.time.hour();
    time["minute"] = gps.time.minute();
    time["second"] = gps.time.second();
    time["centisecond"] = gps.time.centisecond();
    time["valid"] = gps.time.isValid();

    // -------- date --------
    JsonObject date = doc.createNestedObject("date");
    date["day"] = gps.date.day();
    date["month"] = gps.date.month();
    date["year"] = gps.date.year();
    date["valid"] = gps.date.isValid();

    // -------- motion --------
    JsonObject motion = doc.createNestedObject("motion");
    motion["speed_kmph"] = gps.speed.kmph();
    motion["speed_mps"] = gps.speed.mps();
    motion["course_deg"] = gps.course.deg();

    // -------- altitude --------
    doc["altitude_m"] = gps.altitude.meters();

    // -------- satellites --------
    doc["satellites"] = gps.satellites.value();
    doc["hdop"] = gps.hdop.isValid() ? gps.hdop.hdop() : -1;
    String output;
    serializeJson(doc, output);
    webSocket.sendTXT(output);
    Serial.println(output);
  }
}