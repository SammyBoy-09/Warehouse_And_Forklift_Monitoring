# System Architecture Diagrams

## 1. Hardware Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      WAREHOUSE FLOOR                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│   ┌────────────────────┐        ┌──────────────────┐           │
│   │  Raspberry Pi 4B   │        │   Forklift #1    │           │
│   │  (Stationary)      │        │                  │           │
│   │                    │        │  ┌──────────────┐│           │
│   │  ┌──────────────┐ │        │  │Arduino Nano  ││           │
│   │  │   DHT11      │ │        │  │  33 IoT      ││           │
│   │  │  Sensor      │ │        │  │              ││           │
│   │  │ [GPIO4]      │ │        │  │ • IMU        ││           │
│   │  └──────────────┘ │        │  │ • WiFi       ││           │
│   │                    │        │  └──────────────┘│           │
│   │  • Flask Server   │        │         │         │           │
│   │  • MongoDB        │        │  ┌──────▼───────┐│           │
│   │  • MQTT Broker    │◄───────┼──│  GPS Module  ││           │
│   │  • Image AI       │  WiFi  │  │  (UART)      ││           │
│   └────────────────────┘        │  └──────────────┘│           │
│            ▲                    │         │         │           │
│            │                    │  ┌──────▼───────┐│           │
│            │ WiFi/MQTT          │  │  ESP32-CAM   ││           │
│            └────────────────────┼──│              ││           │
│                                 │  │ • Camera     ││           │
│                                 │  │ • WiFi       ││           │
│                                 │  └──────────────┘│           │
│                                 │         │         │           │
│                                 │  ┌──────▼───────┐│           │
│                                 │  │   Battery    ││           │
│                                 │  │ Step-up Conv ││           │
│                                 │  └──────────────┘│           │
│                                 └──────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Data Flow Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         DATA FLOW                                   │
└────────────────────────────────────────────────────────────────────┘

  ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
  │   DHT11     │       │  Arduino    │       │  ESP32-CAM  │
  │   Sensor    │       │  Nano 33    │       │             │
  └──────┬──────┘       └──────┬──────┘       └──────┬──────┘
         │                     │                     │
         │ Temp/Humidity       │ GPS+Accel           │ Images
         │                     │                     │
         ▼                     ▼                     ▼
    ┌────────────────────────────────────────────────────┐
    │             MQTT Broker (Mosquitto)                │
    │                                                    │
    │  Topics:                                          │
    │  • warehouse/environment/data                     │
    │  • warehouse/forklift/+/gps                      │
    │  • warehouse/forklift/+/vibration                │
    │  • warehouse/forklift/+/image                    │
    └────────────────┬───────────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │           Flask Backend Server                      │
    │                                                     │
    │  ┌──────────────────────────────────────────────┐ │
    │  │         MQTT Service                         │ │
    │  │  • Subscribe to all topics                   │ │
    │  │  • Parse JSON messages                       │ │
    │  │  • Route to handlers                         │ │
    │  └───────────────┬──────────────────────────────┘ │
    │                  │                                 │
    │  ┌───────────────▼──────────────────────────────┐ │
    │  │         Business Logic                       │ │
    │  │  • Sensor data processing                    │ │
    │  │  • Image AI (YOLOv8)                        │ │
    │  │  • Alert checking                            │ │
    │  │  • Location tracking                         │ │
    │  └───────────────┬──────────────────────────────┘ │
    │                  │                                 │
    │  ┌───────────────▼──────────────────────────────┐ │
    │  │         MongoDB Models                       │ │
    │  │  • WarehouseSensor                          │ │
    │  │  • Forklift                                  │ │
    │  │  • ForkliftLocation                         │ │
    │  │  • VibrationData                            │ │
    │  │  • Inventory                                 │ │
    │  └───────────────┬──────────────────────────────┘ │
    └──────────────────┼────────────────────────────────┘
                       │
                       ▼
    ┌────────────────────────────────────────────────────┐
    │              MongoDB Database                       │
    │                                                     │
    │  Collections:                                       │
    │  • warehouse_sensors (7-day TTL)                   │
    │  • forklifts                                        │
    │  • forklift_locations (30-day TTL)                 │
    │  • vibration_data (7-day TTL)                      │
    │  • inventory                                        │
    │  • inventory_transactions                          │
    └────────────────┬───────────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │          REST API + WebSocket                       │
    │                                                     │
    │  REST Endpoints (25+):                             │
    │  • GET /api/sensors/environment/current            │
    │  • GET /api/forklift/<id>/location/track          │
    │  • GET /api/analytics/dashboard                    │
    │  • POST /api/inventory/transactions                │
    │                                                     │
    │  WebSocket Events:                                 │
    │  • warehouse_sensor                                │
    │  • forklift_location                               │
    │  • load_detection                                  │
    │  • vibration_alert                                 │
    └────────────────┬───────────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │         React Dashboard (To Be Built)              │
    │                                                     │
    │  • Real-time map with forklift positions           │
    │  • Environmental monitoring charts                 │
    │  • Inventory management table                      │
    │  • Alert notifications                             │
    │  • Performance analytics                           │
    └────────────────────────────────────────────────────┘
```

## 3. Communication Protocol Details

```
┌──────────────────────────────────────────────────────────────┐
│                   COMMUNICATION PROTOCOLS                     │
└──────────────────────────────────────────────────────────────┘

A. MQTT Communication (Devices → Server)
   ┌─────────────┐
   │   Device    │  Publishes to topic
   └──────┬──────┘
          │
          │  JSON Message:
          │  {
          │    "forklift_id": "forklift_1",
          │    "latitude": 12.9716,
          │    "longitude": 77.5946,
          │    "timestamp": 1706611200
          │  }
          │
          ▼
   ┌─────────────────┐
   │  MQTT Broker    │  Port 1883
   │  (Mosquitto)    │
   └──────┬──────────┘
          │
          │  Subscription pattern: warehouse/#
          │
          ▼
   ┌─────────────────┐
   │  Flask Server   │
   │  MQTT Client    │
   └─────────────────┘


B. REST API Communication (Client ↔ Server)
   ┌─────────────┐
   │   Client    │  HTTP Request
   │ (Dashboard) │  GET /api/forklift/forklift_1/location/current
   └──────┬──────┘
          │
          │
          ▼
   ┌─────────────────┐
   │  Flask Server   │  Port 5000
   │  REST API       │
   └──────┬──────────┘
          │
          │  Query MongoDB
          │
          ▼
   ┌─────────────────┐
   │    MongoDB      │  Port 27017
   └──────┬──────────┘
          │
          │  Return data
          │
          ▼
   ┌─────────────────┐
   │   Client        │  JSON Response:
   │  (Dashboard)    │  {
   └─────────────────┘    "forklift_id": "forklift_1",
                          "latitude": 12.9716,
                          "longitude": 77.5946,
                          "timestamp": "2026-01-30T10:30:00"
                        }


C. WebSocket Communication (Server → Dashboard)
   ┌─────────────┐
   │   Server    │  Receives MQTT message
   │             │
   └──────┬──────┘
          │
          │  Process data
          │
          ▼
   ┌─────────────────┐
   │  SocketIO       │  Broadcast event
   │  Server         │  emit('forklift_location', data)
   └──────┬──────────┘
          │
          │  WebSocket connection (Port 5000)
          │
          ▼
   ┌─────────────────┐
   │  Dashboard      │  Real-time update
   │  WebSocket      │  Update map marker
   │  Client         │
   └─────────────────┘
```

## 4. Forklift Component Wiring

```
┌─────────────────────────────────────────────────────────────────┐
│                    FORKLIFT WIRING DIAGRAM                       │
└─────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────┐
                    │   Battery Pack      │
                    │   (7.4V Li-Po)      │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Step-Up Converter  │
                    │   (Output: 5V)      │
                    └──────────┬──────────┘
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
    ┌────────▼────────┐ ┌──────▼──────┐ ┌──────▼──────┐
    │ Arduino Nano    │ │ ESP32-CAM   │ │ GPS Module  │
    │   33 IoT        │ │             │ │             │
    └────────┬────────┘ └─────────────┘ └──────┬──────┘
             │                                  │
             │ Serial1 (TX1/RX1)               │
             └──────────────────────────────────┘

Arduino Nano 33 IoT Pin Connections:
┌──────────────┬─────────────────────────────────┐
│    Pin       │    Connection                   │
├──────────────┼─────────────────────────────────┤
│ 5V           │ Step-up converter output        │
│ GND          │ Common ground                   │
│ TX1 (Pin 1)  │ GPS Module RX                   │
│ RX1 (Pin 0)  │ GPS Module TX                   │
│ Built-in IMU │ LSM6DS3 (internal)             │
│ Built-in WiFi│ WiFiNINA (internal)            │
└──────────────┴─────────────────────────────────┘

ESP32-CAM Pin Connections:
┌──────────────┬─────────────────────────────────┐
│    Pin       │    Connection                   │
├──────────────┼─────────────────────────────────┤
│ 5V           │ Step-up converter output        │
│ GND          │ Common ground                   │
│ GPIO 13      │ Capture button (optional)       │
│ GPIO 33      │ Built-in LED                    │
│ Camera       │ OV2640 (built-in)              │
└──────────────┴─────────────────────────────────┘

GPS Module Connections:
┌──────────────┬─────────────────────────────────┐
│    Pin       │    Connection                   │
├──────────────┼─────────────────────────────────┤
│ VCC          │ 3.3V from Arduino              │
│ GND          │ Common ground                   │
│ TX           │ Arduino RX1                     │
│ RX           │ Arduino TX1                     │
└──────────────┴─────────────────────────────────┘
```

## 5. Raspberry Pi GPIO Connections

```
┌─────────────────────────────────────────────────────────────────┐
│              RASPBERRY PI 4B GPIO PINOUT                         │
└─────────────────────────────────────────────────────────────────┘

    3.3V  (1) (2)  5V
  GPIO2   (3) (4)  5V
  GPIO3   (5) (6)  GND
  GPIO4   (7) (8)  GPIO14  ← DHT11 DATA pin connected here
    GND   (9) (10) GPIO15
 GPIO17  (11) (12) GPIO18
 GPIO27  (13) (14) GND
 GPIO22  (15) (16) GPIO23
    3.3V (17) (18) GPIO24
 GPIO10  (19) (20) GND
  GPIO9  (21) (22) GPIO25
 GPIO11  (23) (24) GPIO8
    GND  (25) (26) GPIO7

DHT11 Sensor Wiring:
┌──────────────┬─────────────────────────────────┐
│ DHT11 Pin    │ Raspberry Pi Pin                │
├──────────────┼─────────────────────────────────┤
│ VCC          │ Pin 1 (3.3V)                   │
│ DATA         │ Pin 7 (GPIO4)                  │
│ NC           │ Not connected                   │
│ GND          │ Pin 6 (GND)                    │
└──────────────┴─────────────────────────────────┘

Note: Add a 10kΩ pull-up resistor between VCC and DATA if not built-in.
```

## 6. Software Architecture Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                    SOFTWARE LAYERS                               │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  Presentation Layer (Frontend - To Be Built)                    │
│  • React Components                                             │
│  • Real-time Charts                                             │
│  • Interactive Map                                              │
│  • Alert Notifications                                          │
└─────────────────────────────────────────────────────────────────┘
                            ▲
                            │ HTTP + WebSocket
                            │
┌─────────────────────────────────────────────────────────────────┐
│  API Layer (Flask Routes)                                       │
│  • sensor_routes.py      → /api/sensors/*                      │
│  • forklift_routes.py    → /api/forklift/*                     │
│  • inventory_routes.py   → /api/inventory/*                    │
│  • analytics_routes.py   → /api/analytics/*                    │
└─────────────────────────────────────────────────────────────────┘
                            ▲
                            │
┌─────────────────────────────────────────────────────────────────┐
│  Business Logic Layer (Services)                                │
│  • mqtt_service.py       → Message handling & routing           │
│  • websocket_service.py  → Real-time broadcasts                │
│  • image_processor.py    → YOLOv8 object detection             │
│  • alert_service.py      → Threshold monitoring                │
└─────────────────────────────────────────────────────────────────┘
                            ▲
                            │
┌─────────────────────────────────────────────────────────────────┐
│  Data Access Layer (Models)                                     │
│  • sensor_data.py        → WarehouseSensor model               │
│  • forklift.py          → Forklift, Location, Vibration        │
│  • inventory.py         → Inventory, Transaction models        │
└─────────────────────────────────────────────────────────────────┘
                            ▲
                            │
┌─────────────────────────────────────────────────────────────────┐
│  Database Layer                                                 │
│  • MongoDB (NoSQL)                                              │
│  • Collections with TTL indexes                                │
│  • Automatic data cleanup                                       │
└─────────────────────────────────────────────────────────────────┘
```

## 7. Message Flow Example

```
Example: Forklift sends GPS location

1. Arduino Nano reads GPS module
   └─> Parses NMEA sentences
   └─> Reads WiFi signal strength

2. Arduino creates JSON message:
   {
     "forklift_id": "forklift_1",
     "latitude": 12.9716,
     "longitude": 77.5946,
     "altitude": 920.5,
     "speed": 5.2,
     "wifi_position": {
       "rssi": -65,
       "bssid": "AA:BB:CC:DD:EE:FF"
     }
   }

3. Arduino publishes to MQTT:
   Topic: warehouse/forklift/forklift_1/gps
   Payload: JSON message

4. MQTT Broker receives and forwards to Flask

5. Flask MQTT Service:
   └─> Receives message
   └─> Calls handle_gps_data()
   └─> Creates ForkliftLocation document
   └─> Saves to MongoDB

6. Flask broadcasts via WebSocket:
   └─> emit('forklift_location', location_data)

7. Dashboard receives WebSocket event:
   └─> Updates map marker
   └─> Updates location trail
   └─> Shows notification

Total latency: < 500ms
```

## 8. Database Schema Relationships

```
┌─────────────────────────────────────────────────────────────────┐
│                  DATABASE RELATIONSHIPS                          │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   Forklift       │
│  ─────────────   │
│  forklift_id (PK)│◄─────────────┐
│  name            │               │
│  status          │               │
│  battery_level   │               │
│  current_load    │               │
└──────────────────┘               │
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
        │                          │                          │
┌───────▼──────────┐   ┌──────────▼─────────┐   ┌───────────▼────────┐
│ForkliftLocation  │   │  VibrationData     │   │InventoryTransaction│
│  ─────────────   │   │  ───────────────   │   │  ─────────────────│
│  forklift_id (FK)│   │  forklift_id (FK)  │   │  forklift_id (FK)  │
│  latitude        │   │  accel_x           │   │  item (FK)         │
│  longitude       │   │  accel_y           │   │  transaction_type  │
│  wifi_position   │   │  accel_z           │   │  quantity          │
│  timestamp       │   │  magnitude         │   │  from_location     │
└──────────────────┘   │  is_anomaly        │   │  to_location       │
                       │  timestamp         │   │  image_url         │
                       └────────────────────┘   │  timestamp         │
                                                └────────────────────┘
                                                         │
                                                         │
                                                ┌────────▼────────┐
                                                │   Inventory     │
                                                │  ─────────────  │
                                                │  item_id (PK)   │
                                                │  item_name      │
                                                │  quantity       │
                                                │  zone           │
                                                │  position       │
                                                │  status         │
                                                └─────────────────┘

┌──────────────────┐
│WarehouseSensor   │  (Independent collection)
│  ─────────────   │
│  temperature     │
│  humidity        │
│  sensor_id       │
│  timestamp       │
└──────────────────┘
```

This diagram file provides visual references for understanding the system architecture, hardware connections, data flow, and communication protocols!
