# ============================================================
# Self-Driving Ambulance - Main Program
# Board:   Adafruit Itsy Bitsy M4 (CircuitPython)
# ============================================================
# TWO MODES:
# 1. WiFi mode  — connects to home WiFi, polls Flask server
# 2. Demo mode  — runs hardcoded route if WiFi fails
#
# SLIDE SWITCH:
# OFF → ambulance waits, does nothing
# ON  → dispatch beep plays → starts
# ============================================================

import time
import board
import digitalio

# ── Slide switch setup ────────────────────────────────────────

switch = digitalio.DigitalInOut(board.A4)
switch.direction = digitalio.Direction.INPUT
switch.pull = digitalio.Pull.DOWN  # False = OFF, True = ON

# ── Import all modules ───────────────────────────────────────

print("Loading motor control...")
from MotorControl import (
    forward, backward, stop, brake,
    turn_left, turn_right,
    forward_for, backward_for,
    turn_left_for, turn_right_for
)

print("Loading siren...")
from SirenLogic import (
    siren_dispatch_beep, siren_arrival_chime, silence
)

print("Loading obstacle avoidance...")
from AmbulanceObstaclesAvoid import (
    get_distance, get_stable_distance,
    avoid_obstacle,
    STOP_DISTANCE, WARNING_DISTANCE,
    CLEAR_DISTANCE, FULL_SPEED, SLOW_SPEED
)

print("All modules loaded! ✅")

# ── WiFi connection ───────────────────────────────────────────

try:
    print("Attempting WiFi connection...")
    import CommandListener
    connect_wifi = CommandListener.connect_wifi
    get_command  = CommandListener.get_command
    send_status  = CommandListener.send_status
    connect_wifi()
    WIFI_ENABLED = True
    print("WiFi mode active ✅")
except (Exception, TimeoutError, OSError) as e:
    print(f"WiFi failed: {e}")
    print("Switching to demo mode 🚗")
    WIFI_ENABLED = False


# ── Helper: drive with obstacle avoidance ────────────────────

def _drive_with_avoidance(seconds):
    """Drive forward for given seconds while avoiding obstacles."""
    start = time.monotonic()
    current_speed = FULL_SPEED

    while time.monotonic() - start < seconds:

        # Stop if switch turned OFF mid-route
        if not switch.value:
            stop()
            silence()
            return False

        distance = get_stable_distance()

        if distance <= STOP_DISTANCE:
            print(f"Obstacle! {distance:.1f}cm — avoiding")
            avoid_obstacle(
                forward, backward,
                turn_left, turn_right, stop
            )
            start = time.monotonic()
            current_speed = FULL_SPEED

        elif distance <= WARNING_DISTANCE:
            if current_speed != SLOW_SPEED:
                print(f"WARNING: {distance:.1f}cm — slowing")
                forward(SLOW_SPEED)
                current_speed = SLOW_SPEED

        elif distance >= CLEAR_DISTANCE:
            if current_speed != FULL_SPEED:
                print(f"CLEAR: {distance:.1f}cm — full speed")
                forward(FULL_SPEED)
                current_speed = FULL_SPEED

        time.sleep(0.05)

    return True


# ── Demo route ────────────────────────────────────────────────

def run_demo_route():
    """
    Custom demo route for small area.
    Returns False if switch turned off mid-route.
    """
    print("\n=== Demo Route Starting ===")
    print("Dispatch received!")
    siren_dispatch_beep()
    time.sleep(0.5)

    print("En route to destination...")

    # Step 1: Forward
    print("Step 1: Forward")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    # Step 2: Turn right
    print("Step 2: Turn right")
    if not switch.value: return False
    turn_right_for(0.6, speed=60)
    time.sleep(0.2)

    # Step 3: Forward
    print("Step 3: Forward")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    # Step 4: Turn left
    print("Step 4: Turn left")
    if not switch.value: return False
    turn_left_for(0.6, speed=60)
    time.sleep(0.2)

    # Step 5: Forward to destination
    print("Step 5: Forward to destination")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    # Arrived
    stop()
    silence()
    print("\n✅ Arrived at destination!")
    siren_arrival_chime()
    time.sleep(2)

    if not switch.value:
        return False

    # Return to start
    print("\nReturning to start...")
    turn_right_for(1.2, speed=60)
    time.sleep(0.2)
    forward(70)
    if not _drive_with_avoidance(1.5): return False
    turn_right_for(0.6, speed=60)
    time.sleep(0.2)
    forward(70)
    if not _drive_with_avoidance(1.5): return False
    turn_right_for(0.6, speed=60)
    time.sleep(0.2)
    forward(70)
    if not _drive_with_avoidance(1.5): return False

    stop()
    print("=== Demo Complete! ===\n")
    time.sleep(3)
    return True


# ── WiFi route (same waypoints as demo) ──────────────────────

def _run_route():
    """Fixed-waypoint route used in WiFi mode. Returns True if completed."""
    print("En route to destination...")

    print("Step 1: Forward")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    print("Step 2: Turn right")
    if not switch.value: return False
    turn_right_for(0.6, speed=60)
    time.sleep(0.2)

    print("Step 3: Forward")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    print("Step 4: Turn left")
    if not switch.value: return False
    turn_left_for(0.6, speed=60)
    time.sleep(0.2)

    print("Step 5: Forward to destination")
    forward(70)
    if not _drive_with_avoidance(1.5):
        return False

    return True


# ── WiFi dispatch mode ────────────────────────────────────────

def run_wifi_mode():
    """Poll Flask server for commands and drive accordingly."""
    print("\n=== WiFi Mode — Waiting for dispatch ===")
    POLL_INTERVAL = 6

    while True:

        # Pause if switch turned OFF
        if not switch.value:
            stop()
            silence()
            print("Switch OFF — stopped!")
            while not switch.value:
                time.sleep(0.1)
            print("Switch ON — resuming!")

        data = get_command()
        if data:
            command = data.get("command", "idle")
            address = data.get("address", "Unknown")
            print(f"Server command: {command}")

            if command == "dispatched":
                print(f"DISPATCH → {address}")
                siren_dispatch_beep()
                send_status("en_route", address)
                time.sleep(0.5)

                completed = _run_route()

                if completed:
                    stop()
                    silence()
                    print("\n✅ Arrived at destination!")
                    siren_arrival_chime()
                    send_status("arrived", address)
                    time.sleep(3)
                    send_status("idle")
                    print("Ready for next call.")
                else:
                    stop()
                    silence()
                    send_status("idle")
                    print("Route interrupted — ready.")

        time.sleep(POLL_INTERVAL)


# ── Main Program ─────────────────────────────────────────────

print("\n=== Self-Driving Ambulance Ready ===")
print("Flip switch to START 🔛")

# Wait for switch to be flipped ON
while not switch.value:
    time.sleep(0.1)

# Switch ON — start!
print("Switch ON — starting!")
siren_dispatch_beep()
time.sleep(1)

if WIFI_ENABLED:
    run_wifi_mode()
else:
    # Demo mode loop
    while True:
        run_demo_route()

        if not switch.value:
            stop()
            silence()
            print("\nSwitch OFF — waiting to restart...")
            print("Flip switch ON to run again!")

            while not switch.value:
                time.sleep(0.1)

            print("Switch ON — restarting route!")
            siren_dispatch_beep()
            time.sleep(1)