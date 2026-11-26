# Self-Driving Ambulance

A WiFi-controlled autonomous ambulance built on an Adafruit Itsy Bitsy M4. A React dashboard dispatches calls, a Flask backend manages state, and CircuitPython firmware drives the vehicle — with real-time obstacle avoidance and live status updates over WebSocket.

---

## Demo

| Status Dashboard | Dispatch Form |
|---|---|
| Live WebSocket status, last-update timestamp, cancel button | Caller name + address form, posts to Flask, triggers the ambulance |

**Full flow:** flip the switch → open the dashboard → click **New Call** → fill in the form → ambulance beeps, drives the route, avoids obstacles → arrival chime → status resets to Idle.

### Dashboard State Changes

![Dashboard going Dispatched → En Route → Arrived → Idle](docs/state-changes.gif)

### Hardware Run

![Ambulance driving its route](docs/demo.gif)

The car receives a dispatch over WiFi, reports `en_route` to the server, executes the route, and announces arrival. Serial console output from a real run:

![CircuitPython serial console during a dispatch](docs/console-output.png)

```
Connecting to WiFi: Tylikcat
WiFi connected! IP: 10.114.98.234
=== WiFi Mode — Waiting for dispatch ===
DISPATCH → 123 Main St
Status sent: en_route → 200
Step 1: Forward → Step 2: Turn right → Step 3: Forward
Step 4: Turn left → Step 5: Forward to destination
Arrived at destination!
```

---

## Architecture

```
┌─────────────────┐        HTTP REST + WebSocket        ┌──────────────────┐
│  React Frontend │ ◄──────────────────────────────────► │  Flask Backend   │
│  (Vite, port    │                                       │  (port 5001)     │
│   5173)         │                                       │                  │
└─────────────────┘                                       └────────┬─────────┘
                                                                   │
                                                          HTTP poll every 6s
                                                                   │
                                                          ┌────────▼─────────┐
                                                          │  CircuitPython   │
                                                          │  Firmware        │
                                                          │  (Itsy Bitsy M4) │
                                                          └──────────────────┘
```

### State Machine

```
idle ──► dispatched ──► en_route ──► arrived ──► idle
          (frontend)    (firmware)   (firmware)
```

---

## Hardware

| Component | Part | Notes |
|---|---|---|
| Microcontroller | Adafruit Itsy Bitsy M4 | CircuitPython 10.x |
| WiFi co-processor | Adafruit AirLift ESP32 (#4201) | SPI via A0–A3 |
| Motor driver | Adafruit TB6612 | Dual H-bridge |
| Motors | 4× TT DC motors | Left pair + right pair |
| Distance sensor | HC-SR04 Ultrasonic | Trigger: D2, Echo: SCL |
| Siren | Passive piezo buzzer | Pin: SDA |
| Switch | Slide switch | Pin: A4, pull-down |

### Wiring Summary

**TB6612 Motor Driver → Itsy Bitsy M4**

| TB6612 | M4 Pin | Function |
|--------|--------|----------|
| PWMA | D9 | Speed — Motor A (left) |
| AIN1 | D7 | Direction — Motor A |
| AIN2 | D5 | Direction — Motor A |
| PWMB | D10 | Speed — Motor B (right) |
| BIN1 | D11 | Direction — Motor B |
| BIN2 | D12 | Direction — Motor B |
| STBY | D13 | Standby (HIGH = active) |
| VM | Battery + | Motor power (7.4 V) |

**AirLift ESP32 → Itsy Bitsy M4**

| AirLift | M4 Pin |
|---------|--------|
| SCK | SCK |
| MISO | MISO |
| MOSI | MOSI |
| CS | A0 |
| BUSY/READY | A1 |
| RESET | A2 |
| GPIO0 | A3 |

**HC-SR04 Ultrasonic Sensor**

```
TRIG → D2
ECHO → 10kΩ voltage divider → SCL
```

**Piezo Buzzer**

```
+ → SDA
− → GND
```

---

## Project Structure

```
.
├── backend/
│   ├── app.py              # Flask REST API + Socket.IO
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── firmware/
│   ├── code.py             # Main program — WiFi mode + demo mode
│   ├── CommandListener.py  # WiFi connection, HTTP poll, status POST
│   ├── MotorControl.py     # Forward, backward, turn, timed moves
│   ├── AmbulanceObstaclesAvoid.py  # HC-SR04 reading + avoidance logic
│   ├── SirenLogic.py       # Buzzer patterns (dispatch beep, arrival chime)
│   ├── settings.toml.example
│   └── lib/                # CircuitPython libraries
│
└── frontend/
    ├── src/
    │   ├── pages/
    │   │   ├── Login.jsx       # JWT login
    │   │   ├── Status.jsx      # Live status dashboard
    │   │   └── CallForm.jsx    # Dispatch form
    │   ├── context/AuthContext.jsx
    │   ├── components/ProtectedRoute.jsx
    │   └── api.js              # Axios instance with JWT interceptor
    ├── .env.example
    └── package.json
```

---

## Getting Started

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your credentials
```

**.env**
```
AMBULANCE_USERNAME=admin
AMBULANCE_PASSWORD=changeme
JWT_SECRET_KEY=your-random-secret-here
```

```bash
python app.py
# Server runs on http://localhost:5001
```

### 2. Frontend

```bash
cd frontend
npm install

cp .env.example .env
# .env already points to localhost:5001 for local development
```

**.env**
```
VITE_API_URL=http://localhost:5001
```

```bash
npm run dev
# Open http://localhost:5173
```

### 3. Firmware

1. Install [CircuitPython 10.x](https://circuitpython.org/board/adafruit_itsybitsy_m4_express/) on the Itsy Bitsy M4.

2. Copy the required libraries to the `CIRCUITPY/lib/` folder:
   - `adafruit_esp32spi`
   - `adafruit_requests`
   - `adafruit_hcsr04`
   - `adafruit_bus_device`

3. Copy all `.py` files from `firmware/` to the root of `CIRCUITPY/`.

4. Create `settings.toml` on the board (copy from `settings.toml.example`):

```toml
CIRCUITPY_WIFI_SSID = "YourWiFiName"
CIRCUITPY_WIFI_PASSWORD = "YourWiFiPassword"
SERVER_URL = "http://YOUR_SERVER_IP:5001"
```

> `SERVER_URL` must be the IP of the machine running Flask on the same network as the board (e.g. `http://10.0.0.10:5001`).

5. Save the files — CircuitPython auto-reloads and the ambulance starts up.

---

## API Reference

All endpoints except `/login` and the firmware endpoints require a JWT Bearer token.

### Authentication

| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| POST | `/login` | `{ username, password }` | `{ token }` |

### Dashboard Endpoints (JWT required)

| Method | Endpoint | Body | Description |
|--------|----------|------|-------------|
| GET | `/status` | — | Current ambulance state |
| POST | `/call` | `{ address, caller_name }` | Dispatch the ambulance |
| POST | `/cancel` | — | Cancel an active call |
| POST | `/update-state` | `{ status }` | Manually set state |

### Firmware Endpoints (no JWT)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/ambulance/command` | Firmware polls this for dispatch commands |
| POST | `/ambulance/status` | Firmware posts its current state |

### WebSocket

Connect to the Socket.IO server at `VITE_API_URL`. The server emits `ambulance_update` with the full state object on every state change and on connect.

```js
socket.on('ambulance_update', (data) => {
  // { status, address, caller_name, updated_at }
})
```

---

## Ambulance Modes

### WiFi Mode (default)
Connects to WiFi on boot and polls `GET /ambulance/command` every 6 seconds. When the server returns `dispatched`, it runs the fixed waypoint route, then posts `arrived` followed by `idle`.

### Demo Mode (fallback)
Runs automatically if WiFi connection fails. Executes the same hardcoded route with no server communication — useful for testing the hardware without a network.

---

## Obstacle Avoidance

The HC-SR04 sensor is read 3× per cycle and averaged. Thresholds:

| Distance | Action |
|----------|--------|
| > 40 cm | Full speed (80%) |
| 15–30 cm | Slow down (40%) |
| < 15 cm | Stop, back up, scan left/right, turn toward clearer side |

---

## Deployment

The backend includes a `Dockerfile` for container deployment. The frontend can be built with `npm run build` and served as static files.

For production, set `VITE_API_URL` in the frontend `.env` to your public backend URL before building, and update `SERVER_URL` in the board's `settings.toml` to match.

---

## License

MIT
