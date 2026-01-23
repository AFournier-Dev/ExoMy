#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import print_function
import Adafruit_PCA9685
import yaml
import os

# ---------------------------------------------------------------------------
# Load configuration
# ---------------------------------------------------------------------------

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "exomy.yaml")

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

config = load_config()

# ---------------------------------------------------------------------------
# PCA9685 setup
# ---------------------------------------------------------------------------

pwm = Adafruit_PCA9685.PCA9685()
pwm.set_pwm_freq(50)

# ---------------------------------------------------------------------------
# Extract pins from config
# ---------------------------------------------------------------------------

drive_pins = {
    "fl": config["pin_drive_fl"],
    "fr": config["pin_drive_fr"],
    "cl": config["pin_drive_cl"],
    "cr": config["pin_drive_cr"],
    "rl": config["pin_drive_rl"],
    "rr": config["pin_drive_rr"],
}

steer_pins = {
    "fl": config["pin_steer_fl"],
    "fr": config["pin_steer_fr"],
    "cl": config["pin_steer_cl"],
    "cr": config["pin_steer_cr"],
    "rl": config["pin_steer_rl"],
    "rr": config["pin_steer_rr"],
}

# ---------------------------------------------------------------------------
# Drive motor type
# ---------------------------------------------------------------------------

drive_type = config.get("drive_motor_type", "parallax").lower()

# Load per‑motor neutral values (MG996R)
drive_neutral = {
    "fl": config.get("drive_pwm_neutral_fl", config.get("drive_pwm_neutral", 300)),
    "fr": config.get("drive_pwm_neutral_fr", config.get("drive_pwm_neutral", 300)),
    "cl": config.get("drive_pwm_neutral_cl", config.get("drive_pwm_neutral", 300)),
    "cr": config.get("drive_pwm_neutral_cr", config.get("drive_pwm_neutral", 300)),
    "rl": config.get("drive_pwm_neutral_rl", config.get("drive_pwm_neutral", 300)),
    "rr": config.get("drive_pwm_neutral_rr", config.get("drive_pwm_neutral", 300)),
}

# ---------------------------------------------------------------------------
# Steering parameters (ESA original)
# ---------------------------------------------------------------------------

steer_neutral = {
    "fl": config.get("steer_pwm_neutral_fl", 300),
    "fr": config.get("steer_pwm_neutral_fr", 300),
    "cl": config.get("steer_pwm_neutral_cl", 300),
    "cr": config.get("steer_pwm_neutral_cr", 300),
    "rl": config.get("steer_pwm_neutral_rl", 300),
    "rr": config.get("steer_pwm_neutral_rr", 300),
}

STEER_RANGE = config.get("steer_pwm_range", 250)

# ---------------------------------------------------------------------------
# Drive direction (ESA logic: left side inverted)
# ---------------------------------------------------------------------------

drive_direction = {
    "fl": -1,
    "fr":  1,
    "cl": -1,
    "cr":  1,
    "rl": -1,
    "rr":  1,
}

# ---------------------------------------------------------------------------
# Motors class (API required by motor_node.py)
# ---------------------------------------------------------------------------

class Motors:
    def __init__(self):
        print("[motors.py] Hybrid driver: MG996R drive + ESA steering + ESA drive inversion")

    # ----------------------------------------------------------------------
    # Steering: cmds.motor_angles = array of 6 angles IN DEGREES (ESA)
    # ----------------------------------------------------------------------
    def setSteering(self, angles_deg):
        wheels = ["fl", "fr", "cl", "cr", "rl", "rr"]

        for i, w in enumerate(wheels):
            angle_deg = angles_deg[i]  # ESA sends degrees
            pwm_val = int(steer_neutral[w] + (angle_deg / 90.0) * STEER_RANGE)
            pwm.set_pwm(steer_pins[w], 0, pwm_val)

    # ----------------------------------------------------------------------
    # Driving: cmds.motor_speeds = array of 6 speeds in [-1.0, +1.0]
    # ----------------------------------------------------------------------
    def setDriving(self, speeds):
        wheels = ["fl", "fr", "cl", "cr", "rl", "rr"]

        for i, w in enumerate(wheels):
            speed = max(-1.0, min(1.0, speeds[i]))  # clamp

            # Apply ESA inversion for left side
            speed_dir = speed * drive_direction[w]

            if drive_type == "mg996r":
                pwm_val = int(drive_neutral[w] + speed_dir * 100)
            else:
                pwm_val = int(config.get("drive_pwm_neutral", 300) + speed_dir * 100)

            pwm.set_pwm(drive_pins[w], 0, pwm_val)

    # ----------------------------------------------------------------------
    # Stop all motors
    # ----------------------------------------------------------------------
    def stopMotors(self):
        wheels = ["fl", "fr", "cl", "cr", "rl", "rr"]

        for w in wheels:
            # Drive stop
            if drive_type == "mg996r":
                pwm.set_pwm(drive_pins[w], 0, drive_neutral[w])
            else:
                pwm.set_pwm(drive_pins[w], 0, config.get("drive_pwm_neutral", 300))

            # Steering stop (individual neutral)
            pwm.set_pwm(steer_pins[w], 0, steer_neutral[w])

        print("[motors.py] Motors stopped.")

