# ============================================================
# Self-Driving Ambulance - WiFi Command Listener
# Board:   Adafruit Itsy Bitsy M4 (CircuitPython 10.x)
# Module:  Adafruit AirLift ESP32 WiFi Co-Processor (#4201)
# ============================================================
#
# WIRING GUIDE - AirLift (#4201) to Itsy Bitsy M4:
# -----------------------------------------
# AirLift Pin | Itsy Bitsy M4 Pin | Notes
# ------------|-------------------|---------------------------
# SCK         | SCK               | SPI Clock
# MISO        | MISO              | SPI Data Out
# MOSI        | MOSI              | SPI Data In
# CS          | A0                | Chip Select
# BUSY/READY  | A1                | Ready signal
# RESET       | A2                | Reset pin
# GPIO0       | A3                | Boot mode
# VIN         | 3V                | Power
# GND         | GND               | Ground
# ============================================================

import board
import busio
import digitalio
import time
import json
import os

# ── WiFi libraries (CircuitPython 10.x) ──────────────────────
import adafruit_requests
from adafruit_esp32spi import adafruit_esp32spi
import adafruit_esp32spi.adafruit_esp32spi_socketpool as socketpool

# ── WiFi + Server Settings ───────────────────────────────────
# Read from settings.toml automatically

WIFI_SSID     = os.getenv("CIRCUITPY_WIFI_SSID")
WIFI_PASSWORD = os.getenv("CIRCUITPY_WIFI_PASSWORD")
SERVER_URL    = os.getenv("SERVER_URL", "http://10.0.0.133:5001")  # ✅ fixed
POLL_INTERVAL = 3

# ── AirLift ESP32 Pin Setup ───────────────────────────────────
# Using A0-A3 — no conflict with motors, sensor, or siren

spi = busio.SPI(board.SCK, board.MOSI, board.MISO)

esp32_cs    = digitalio.DigitalInOut(board.A0)
esp32_ready = digitalio.DigitalInOut(board.A1)
esp32_reset = digitalio.DigitalInOut(board.A2)
esp32_gpio0 = digitalio.DigitalInOut(board.A3)

esp = adafruit_esp32spi.ESP_SPIcontrol(
    spi,
    esp32_cs,
    esp32_ready,
    esp32_reset,
    esp32_gpio0
)

pool     = None
requests = None

class _ESP32SSL:
    """Passthrough SSL — the ESP32 hardware handles the actual TLS."""
    def wrap_socket(self, sock, server_hostname=None):
        return sock


# ── Connect to WiFi ───────────────────────────────────────────

def connect_wifi():
    """Connect to WiFi, then set up the HTTP session."""
    global pool, requests
    print(f"Connecting to WiFi: {WIFI_SSID}")
    while not esp.is_connected:
        try:
            esp.connect_AP(WIFI_SSID, WIFI_PASSWORD)
        except RuntimeError as e:
            print(f"Connection failed: {e} — retrying...")
            time.sleep(2)
    print(f"WiFi connected! ✅")
    print(f"IP: {esp.pretty_ip(esp.ip_address)}")
    time.sleep(1)
    pool     = socketpool.SocketPool(esp)
    requests = adafruit_requests.Session(pool, _ESP32SSL())


# ── Fetch Command from Server ─────────────────────────────────

def get_command():
    """Poll Flask server for dispatch commands. Returns dict or None."""
    for attempt in range(3):
        try:
            url = f"{SERVER_URL}/ambulance/command"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                response.close()
                return data
            response.close()
            return None
        except Exception as e:
            print(f"Request failed (attempt {attempt + 1}): {e}")
            time.sleep(2)
    # 3 failures — reset ESP32 and reconnect
    print("Too many failures — reconnecting WiFi...")
    connect_wifi()
    return None


# ── Send Status to Server ─────────────────────────────────────

def send_status(status, address=None):
    """Send ambulance status to Flask server."""
    for attempt in range(3):
        try:
            url = f"{SERVER_URL}/ambulance/status"
            payload = {"status": status}
            if address:
                payload["address"] = address
            headers = {"Content-Type": "application/json"}
            response = requests.post(
                url,
                data=json.dumps(payload),
                headers=headers,
                timeout=10
            )
            print(f"Status sent: {status} → {response.status_code}")
            response.close()
            return
        except Exception as e:
            print(f"Status update failed (attempt {attempt + 1}): {e}")
            time.sleep(2)

# ── ✅ No auto-running code below — safe to import ───────────
