#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import print_function

import Adafruit_PCA9685
import yaml
import time
import os
import sys

# Path to configuration file (relative to this script)
config_filename = os.path.join(os.path.dirname(__file__), '..', 'config', 'exomy.yaml')

# Python 2 / 3 compatible input function
try:
    input_func = raw_input  # Python 2
except NameError:
    input_func = input      # Python 3


def load_config(path):
    """Load the YAML configuration file."""
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def save_config(path, config):
    """Save the YAML configuration file."""
    with open(path, 'w') as f:
        yaml.safe_dump(config, f, default_flow_style=False)


def get_drive_motor_type(config):
    """
    Get the drive motor type from configuration.

    Supported values:
    - "parallax" : original ExoMy Parallax continuous rotation servos
    - "mg996r"   : MG996R-360 continuous rotation servos (software neutral calibration)
    """
    return config.get('drive_motor_type', 'parallax').lower()


def get_driving_pins(config):
    """
    Build a dictionary mapping wheel names to PWM pins.

    Wheel names:
    - fl, fr, cl, cr, rl, rr
    """
    pins = {}

    # The keys are defined in exomy.yaml as pin_drive_fl, pin_drive_fr, etc.
    mapping = {
        'fl': 'pin_drive_fl',
        'fr': 'pin_drive_fr',
        'cl': 'pin_drive_cl',
        'cr': 'pin_drive_cr',
        'rl': 'pin_drive_rl',
        'rr': 'pin_drive_rr',
    }

    for name, key in mapping.items():
        if key in config:
            pins[name] = config[key]

    return pins


def get_global_drive_pwm_neutral(config):
    """
    Get the global drive_pwm_neutral value from configuration.

    This is the original ExoMy parameter used for Parallax servos.
    """
    if 'drive_pwm_neutral' in config:
        return config['drive_pwm_neutral']

    default_value = 300
    print('The parameter drive_pwm_neutral could not be found in exomy.yaml.')
    print('It was set to the default value: {}\n'.format(default_value))
    return default_value


def get_per_motor_neutral(config, global_neutral):
    """
    Get per-motor neutral PWM values.

    If per-motor values are not defined, fall back to the global neutral.
    Keys used:
    - drive_pwm_neutral_fl, drive_pwm_neutral_fr, ...
    """
    per_motor = {}

    mapping = {
        'fl': 'drive_pwm_neutral_fl',
        'fr': 'drive_pwm_neutral_fr',
        'cl': 'drive_pwm_neutral_cl',
        'cr': 'drive_pwm_neutral_cr',
        'rl': 'drive_pwm_neutral_rl',
        'rr': 'drive_pwm_neutral_rr',
    }

    for name, key in mapping.items():
        if key in config:
            per_motor[name] = config[key]
        else:
            per_motor[name] = global_neutral

    return per_motor


def set_per_motor_neutral_in_config(config, per_motor_neutral):
    """
    Store per-motor neutral PWM values back into the configuration.

    Keys written:
    - drive_pwm_neutral_fl, drive_pwm_neutral_fr, ...
    """
    mapping = {
        'fl': 'drive_pwm_neutral_fl',
        'fr': 'drive_pwm_neutral_fr',
        'cl': 'drive_pwm_neutral_cl',
        'cr': 'drive_pwm_neutral_cr',
        'rl': 'drive_pwm_neutral_rl',
        'rr': 'drive_pwm_neutral_rr',
    }

    for name, key in mapping.items():
        if name in per_motor_neutral:
            config[key] = int(per_motor_neutral[name])

    return config


def parallax_calibration(pwm, config):
    """
    Parallax calibration mode.

    This mode sends the global drive_pwm_neutral value to all driving motors.
    The user must mechanically adjust the potentiometer on each Parallax servo
    until the motor stops moving.
    """
    print("\nParallax drive motor calibration mode selected.")
    print("This mode assumes original Parallax continuous rotation servos.")
    print("The script will send the stop PWM signal to all driving motors.")
    print("You must adjust the mechanical screw on each servo until it stands still.\n")

    pins = get_driving_pins(config)
    if not pins:
        print("No driving pins found in configuration. Aborting.")
        return

    value = get_global_drive_pwm_neutral(config)

    print("Using global drive_pwm_neutral value: {} (PCA9685 units)".format(value))
    print("Sending this value to all driving motors...")

    for name, pin in pins.items():
        print("  Motor: {}, pin: {}, PWM: {}".format(name, pin, value))
        pwm.set_pwm(pin, 0, value)
        time.sleep(0.1)

    input_func('\nAdjust all Parallax servos until they stop moving.\n'
               'Press Enter when you are done to complete configuration.\n')

    # Stop all motors
    for name, pin in pins.items():
        pwm.set_pwm(pin, 0, 0)

    print("Parallax calibration finished.\n")


def calibrate_single_mg996r_motor(pwm, motor_name, pin, current_neutral):
    """
    Interactively calibrate a single MG996R-360 motor.

    The user visually checks when the motor stops rotating and adjusts the PWM value.
    """
    print("\n--- Calibrating motor: {} (pin {}) ---".format(motor_name, pin))
    print("Current neutral PWM value: {} (PCA9685 units)".format(current_neutral))
    print("You will test different PWM values until the motor stops moving.")
    print("Typical neutral range is around 290 - 330 for 50 Hz and 1.5 ms pulse.\n")

    pwm_value = int(current_neutral)

    while True:
        print("Testing PWM value: {}".format(pwm_value))
        pwm.set_pwm(pin, 0, pwm_value)
        print("Observe the motor:")
        print("  - If it rotates forward: neutral is LOWER than this value.")
        print("  - If it rotates backward: neutral is HIGHER than this value.")
        print("  - If it does not move: this is a good neutral candidate.")

        ans = input_func("Is the motor stopped at this PWM? [y/n] "
                         "(or 'u' increase, 'd' decrease, 'q' abort): ").strip().lower()

        if ans == 'y':
            print("Neutral PWM for motor '{}' set to {}.\n".format(motor_name, pwm_value))
            return pwm_value

        elif ans == 'u':
            step = input_func("Increase by how many units? [default 2]: ").strip()
            try:
                step = int(step) if step else 2
            except ValueError:
                step = 2
            pwm_value += step

        elif ans == 'd':
            step = input_func("Decrease by how many units? [default 2]: ").strip()
            try:
                step = int(step) if step else 2
            except ValueError:
                step = 2
            pwm_value -= step

        elif ans == 'n':
            new_val = input_func("Enter new PWM value (integer): ").strip()
            try:
                pwm_value = int(new_val)
            except ValueError:
                print("Invalid value, keeping previous PWM.")

        elif ans == 'q':
            print("Aborting calibration for motor '{}'.".format(motor_name))
            return current_neutral

        else:
            print("Unknown command, please answer with y/n/u/d/q.")

        time.sleep(0.3)


def mg996r_calibration(pwm, config):
    """
    MG996R-360 calibration mode.

    This mode performs software-based neutral calibration for each driving motor.
    It stores per-motor neutral PWM values in exomy.yaml.
    """
    print("\nMG996R-360 drive motor calibration mode selected.")
    print("This mode assumes MG996R-360 continuous rotation servos without mechanical neutral adjustment.")
    print("The script will help you find a neutral PWM value for each motor individually.\n")

    pins = get_driving_pins(config)
    if not pins:
        print("No driving pins found in configuration. Aborting.")
        return

    global_neutral = get_global_drive_pwm_neutral(config)
    per_motor_neutral = get_per_motor_neutral(config, global_neutral)

    # Define a stable order for calibration
    motor_order = ['fl', 'fr', 'cl', 'cr', 'rl', 'rr']

    for name in motor_order:
        if name not in pins:
            continue

        pin = pins[name]
        current = per_motor_neutral.get(name, global_neutral)
        new_neutral = calibrate_single_mg996r_motor(pwm, name, pin, current)
        per_motor_neutral[name] = int(new_neutral)

        # Stop this motor after calibration step
        pwm.set_pwm(pin, 0, 0)
        time.sleep(0.2)

    # Store per-motor neutral values back into configuration
    config = set_per_motor_neutral_in_config(config, per_motor_neutral)
    save_config(config_filename, config)

    print("\nPer-motor neutral PWM values have been saved to exomy.yaml.")
    print("You may now adapt your motor control code to use these per-motor neutral values.\n")


if __name__ == "__main__":
    print(
        r'''
$$$$$$$$\                     $$\      $$\           
$$  _____|                    $$$\    $$$ |          
$$ |      $$\   $$\  $$$$$$\  $$$$\  $$$$ |$$\   $$\ 
$$$$$\    \$$\ $$  |$$  __$$\ $$\$$\$$ $$ |$$ |  $$ |
$$  __|    \$$$$  / $$ /  $$ |$$ \$$$  $$ |$$ |  $$ |
$$ |       $$  $$<  $$ |  $$ |$$ |\$  /$$ |$$ |  $$ |
$$$$$$$$\ $$  /\$$\ \$$$$$$  |$$ | \_/ $$ |\$$$$$$$ |
\________|\__/  \__| \______/ \__|     \__| \____$$ |
                                           $$\   $$ |
                                           \$$$$$$  |
                                            \______/ 
        '''
    )
    print(
        '''
This script helps you to set the neutral PWM values of the driving motors correctly.

It supports two modes:
  - Parallax mode: original ExoMy continuous rotation servos with mechanical adjustment screw.
  - MG996R mode: MG996R-360 continuous rotation servos with software-based neutral calibration.

The mode is selected via the "drive_motor_type" parameter in exomy.yaml:
  drive_motor_type: "parallax"   # or "mg996r"
        '''
    )

    if not os.path.exists(config_filename):
        print("exomy.yaml does not exist. Run config_motor_pins.py first to generate it.")
        sys.exit(1)

    try:
        config = load_config(config_filename)
    except Exception as e:
        print("Failed to load configuration file '{}': {}".format(config_filename, e))
        sys.exit(1)

    motor_type = get_drive_motor_type(config)
    print("Detected drive motor type: '{}'".format(motor_type))

    # Initialize PCA9685
    pwm = Adafruit_PCA9685.PCA9685()
    pwm.set_pwm_freq(50)  # 50 Hz is typical for servos

    if motor_type == 'parallax':
        parallax_calibration(pwm, config)
    elif motor_type == 'mg996r':
        mg996r_calibration(pwm, config)
    else:
        print("Unknown drive_motor_type '{}'. Please set it to 'parallax' or 'mg996r' in exomy.yaml.".format(motor_type))
        sys.exit(1)

    print("Drive motor neutral calibration finished.")

