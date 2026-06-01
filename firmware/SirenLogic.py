# ============================================================
# Self-Driving Ambulance - Siren Sound
# Board:   Adafruit Itsy Bitsy M4 (CircuitPython)
# Part:    Piezo Buzzer (passive)
# ============================================================
#
# WIRING:
# Piezo + → M4 SDA
# Piezo − → GND
# ============================================================

import board
import pwmio
import time

# ── Buzzer Setup ─────────────────────────────────────────────

buzzer = pwmio.PWMOut(
    board.SDA,          # ✅ Changed from D6 to SDA
    frequency=440,
    duty_cycle=0,
    variable_frequency=True
)

# ── Helper: Silence ───────────────────────────────────────────

def silence(duration=0):
    """Stop buzzer sound."""
    buzzer.duty_cycle = 0
    if duration > 0:
        time.sleep(duration)

# ── Siren Patterns ───────────────────────────────────────────

def siren_wail(cycles=2):
    """Classic ambulance wail - sweeps UP then DOWN in pitch."""
    for _ in range(cycles):
        freq = 600
        while freq <= 1200:
            buzzer.frequency = int(freq)
            buzzer.duty_cycle = 32768
            time.sleep(0.01)
            freq += 20
        freq = 1200
        while freq >= 600:
            buzzer.frequency = int(freq)
            buzzer.duty_cycle = 32768
            time.sleep(0.01)
            freq -= 20
    silence()


def siren_yelp(cycles=4):
    """Fast yelp pattern - quick high-low beeps."""
    for _ in range(cycles):
        buzzer.frequency = 1400
        buzzer.duty_cycle = 32768
        time.sleep(0.08)
        buzzer.frequency = 800
        buzzer.duty_cycle = 32768
        time.sleep(0.08)
        silence(0.02)
    silence()


def siren_dispatch_beep():
    """Short beep when ambulance receives a dispatch command."""
    print("Dispatch received!")
    for _ in range(3):
        buzzer.frequency = 1200
        buzzer.duty_cycle = 32768
        time.sleep(0.1)
        silence(0.08)
    silence()


def siren_arrival_chime():
    """Pleasant chime when ambulance arrives at destination."""
    print("Arrived at destination!")
    notes = [523, 659, 784, 1047]  # C5, E5, G5, C6
    for note in notes:
        buzzer.frequency = note
        buzzer.duty_cycle = 32768
        time.sleep(0.15)
        silence(0.05)
    silence()


def ambulance_siren(duration_seconds=10):
    """Full ambulance siren alternating wail and yelp."""
    print(f"Siren ON for {duration_seconds} seconds")
    start_time = time.monotonic()
    while time.monotonic() - start_time < duration_seconds:
        siren_wail(cycles=1)
        siren_yelp(cycles=4)
    silence()
    print("Siren OFF")

# ── ✅ No auto-running code below — safe to import ───────────
