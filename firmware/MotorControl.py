# ============================================================
# Self-Driving Ambulance - Motor Control
# Board:   Adafruit Itsy Bitsy M4 (CircuitPython)
# Driver:  Adafruit TB6612 Motor Driver
# Motors:  4x TT DC Motors (left pair + right pair)
# ============================================================
#
# WIRING GUIDE - TB6612 to Itsy Bitsy M4:
# -----------------------------------------
# TB6612 Pin  | Itsy Bitsy M4 Pin | Description
# ------------|-------------------|---------------------------
# PWMA        | D9  (PWM)         | Speed control - Motor A
# AIN1        | D7                | Direction - Motor A
# AIN2        | D5                | Direction - Motor A
# PWMB        | D10 (PWM)         | Speed control - Motor B
# BIN1        | D11               | Direction - Motor B
# BIN2        | D12               | Direction - Motor B
# STBY        | D13               | Standby (HIGH = active)
# VCC         | 3V                | Logic power
# VM          | Battery (+)       | Motor power (7.4V)
# GND         | GND               | Ground (share with M4)
# ============================================================

import board
import pwmio
import digitalio
import time

# ── Pin Setup ────────────────────────────────────────────────

# Motor A (LEFT side motors)
PWMA = pwmio.PWMOut(board.D9, frequency=1000)
AIN1 = digitalio.DigitalInOut(board.D7)
AIN2 = digitalio.DigitalInOut(board.D5)
AIN1.direction = digitalio.Direction.OUTPUT
AIN2.direction = digitalio.Direction.OUTPUT

# Motor B (RIGHT side motors)
PWMB = pwmio.PWMOut(board.D10, frequency=1000)
BIN1 = digitalio.DigitalInOut(board.D11)
BIN2 = digitalio.DigitalInOut(board.D12)
BIN1.direction = digitalio.Direction.OUTPUT
BIN2.direction = digitalio.Direction.OUTPUT

# Standby pin - must be HIGH to enable motors
STBY = digitalio.DigitalInOut(board.D13)
STBY.direction = digitalio.Direction.OUTPUT
STBY.value = True


# ── Helper: Set Speed ────────────────────────────────────────

def set_speed(pwm_pin, speed):
    """Set motor speed 0-100%"""
    speed = max(0, min(100, speed))
    pwm_pin.duty_cycle = int(speed / 100 * 65535)


# ── Core Movement Functions ───────────────────────────────────

def forward(speed=80):
    """Drive both motors forward."""
    AIN1.value = True
    AIN2.value = False
    set_speed(PWMA, speed)
    BIN1.value = True
    BIN2.value = False
    set_speed(PWMB, speed)
    print(f"FORWARD {speed}%")


def backward(speed=80):
    """Drive both motors backward."""
    AIN1.value = False
    AIN2.value = True
    set_speed(PWMA, speed)
    BIN1.value = False
    BIN2.value = True
    set_speed(PWMB, speed)
    print(f"BACKWARD {speed}%")


def turn_left(speed=70):
    """Turn left - left motors reverse, right motors forward."""
    AIN1.value = False
    AIN2.value = True
    set_speed(PWMA, speed)
    BIN1.value = True
    BIN2.value = False
    set_speed(PWMB, speed)
    print(f"TURN LEFT {speed}%")


def turn_right(speed=70):
    """Turn right - left motors forward, right motors reverse."""
    AIN1.value = True
    AIN2.value = False
    set_speed(PWMA, speed)
    BIN1.value = False
    BIN2.value = True
    set_speed(PWMB, speed)
    print(f"TURN RIGHT {speed}%")


def stop():
    """Stop all motors immediately."""
    set_speed(PWMA, 0)
    set_speed(PWMB, 0)
    AIN1.value = False
    AIN2.value = False
    BIN1.value = False
    BIN2.value = False
    print("STOP")


def brake():
    """Hard brake - motors actively resist movement."""
    AIN1.value = True
    AIN2.value = True
    BIN1.value = True
    BIN2.value = True
    set_speed(PWMA, 100)
    set_speed(PWMB, 100)
    print("BRAKE")


# ── Timed Movement Helpers ───────────────────────────────────

def forward_for(seconds, speed=80):
    """Move forward for a set number of seconds, then stop."""
    forward(speed)
    time.sleep(seconds)
    stop()


def backward_for(seconds, speed=80):
    """Move backward for a set number of seconds, then stop."""
    backward(speed)
    time.sleep(seconds)
    stop()


def turn_left_for(seconds, speed=70):
    """Turn left for a set number of seconds, then stop."""
    turn_left(speed)
    time.sleep(seconds)
    stop()


def turn_right_for(seconds, speed=70):
    """Turn right for a set number of seconds, then stop."""
    turn_right(speed)
    time.sleep(seconds)
    stop()

# ── ✅ No auto-running code below — safe to import ───────────
