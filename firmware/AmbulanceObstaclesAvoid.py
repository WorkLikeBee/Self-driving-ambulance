# ============================================================
# Self-Driving Ambulance - Obstacle Avoidance
# Board:   Adafruit Itsy Bitsy M4 (CircuitPython)
# Sensor:  HC-SR04 Ultrasonic Distance Sensor
# ============================================================
#
# WIRING:
# HC-SR04 VCC  → 3V rail
# HC-SR04 GND  → GND rail
# HC-SR04 TRIG → M4 D2
# HC-SR04 ECHO → 10kΩ → M4 SCL
#                          ↓
#                        10kΩ
#                          ↓
#                         GND
# ============================================================

import board
import time
import adafruit_hcsr04

# ── Distance Sensor Setup ────────────────────────────────────

sonar = adafruit_hcsr04.HCSR04(
    trigger_pin=board.D2,
    echo_pin=board.SCL      # ✅ Changed from D3 to SCL
)

# ── Distance Thresholds (in centimeters) ─────────────────────

STOP_DISTANCE    = 15   # Stop if closer than 15cm
WARNING_DISTANCE = 30   # Slow down if closer than 30cm
CLEAR_DISTANCE   = 40   # Full speed if farther than 40cm

FULL_SPEED = 80
SLOW_SPEED = 40

# ── Distance Reading Functions ───────────────────────────────

def get_distance():
    """Read distance from HC-SR04. Returns cm or 999 if failed."""
    try:
        return sonar.distance
    except RuntimeError:
        return 999


def get_stable_distance(samples=3):
    """Take multiple readings and return the average."""
    readings = []
    for _ in range(samples):
        d = get_distance()
        if d < 400:
            readings.append(d)
        time.sleep(0.02)
    if not readings:
        return 999
    return sum(readings) / len(readings)


# ── Obstacle Avoidance Maneuver ──────────────────────────────
# NOTE: Motor functions are imported in code.py
# These functions are called from code.py main loop

def avoid_obstacle(forward_fn, backward_fn, turn_left_fn,
                   turn_right_fn, stop_fn):
    """
    Full avoidance sequence when obstacle is too close.
    Accepts motor functions as parameters to avoid circular imports.
    """
    print("Obstacle detected! Avoiding...")

    stop_fn()
    time.sleep(0.3)

    # Back up
    backward_fn(speed=50)
    time.sleep(0.6)
    stop_fn()
    time.sleep(0.2)

    # Scan LEFT
    turn_left_fn(speed=50)
    time.sleep(0.5)
    stop_fn()
    time.sleep(0.1)
    left_distance = get_stable_distance()
    print(f"Left: {left_distance:.1f} cm")

    # Return to center
    turn_right_fn(speed=50)
    time.sleep(0.5)
    stop_fn()
    time.sleep(0.1)

    # Scan RIGHT
    turn_right_fn(speed=50)
    time.sleep(0.5)
    stop_fn()
    time.sleep(0.1)
    right_distance = get_stable_distance()
    print(f"Right: {right_distance:.1f} cm")

    # Return to center
    turn_left_fn(speed=50)
    time.sleep(0.5)
    stop_fn()
    time.sleep(0.1)

    # Turn toward clearer side
    if left_distance > right_distance:
        print("Turning LEFT - more space")
        turn_left_fn(speed=60)
    else:
        print("Turning RIGHT - more space")
        turn_right_fn(speed=60)

    time.sleep(0.6)
    stop_fn()
    time.sleep(0.2)

    print("Resuming forward...")
    forward_fn(FULL_SPEED)

# ── ✅ No auto-running code below — safe to import ───────────
