import Adafruit_PCA9685
import yaml
import time
import os

config_filename = '../config/exomy.yaml'


def get_steering_motor_pins():
    steering_motor_pins = {}
    with open(config_filename, 'r') as file:
        param_dict = yaml.load(file, Loader=yaml.SafeLoader)

    for param_key, param_value in param_dict.items():
        if 'pin_steer_' in str(param_key):
            steering_motor_pins[param_key] = param_value
    return steering_motor_pins


def get_steering_pwm_neutral_values():
    steering_pwm_neutral_values = {}
    with open(config_filename, 'r') as file:
        param_dict = yaml.load(file, Loader=yaml.SafeLoader)

    for param_key, param_value in param_dict.items():
        if 'steer_pwm_neutral_' in str(param_key):
            steering_pwm_neutral_values[param_key] = param_value
    return steering_pwm_neutral_values


def get_position_name(name):
    if '_fl' in name:
        return 'Front Left'
    elif '_fr' in name:
        return 'Front Right'
    elif '_cl' in name:
        return 'Center Left'
    elif '_cr' in name:
        return 'Center Right'
    elif '_rl' in name:
        return 'Rear Left'
    elif '_rr' in name:
        return 'Rear Right'
    return ''


def update_config_file(steering_pwm_neutral_dict):
    output = ''
    with open(config_filename, 'rt') as file:
        for line in file:
            for key, value in steering_pwm_neutral_dict.items():
                if key in line:
                    line = line.replace(line.split(': ', 1)[1], str(value) + '\n')
                    break
            output += line

    with open(config_filename, 'w') as file:
        file.write(output)


if __name__ == "__main__":
    print(
        '''
$$$$$$$$\\                     $$\\      $$\\           
$$  _____|                    $$$\\    $$$ |          
$$ |      $$\\   $$\\  $$$$$$\\  $$$$\\  $$$$ |$$\\   $$\\ 
$$$$$\\    \\$$\\ $$  |$$  __$$\\ $$\\$$\\$$ $$ |$$ |  $$ |
$$  __|    \\$$$$  / $$ /  $$ |$$ \\$$$  $$ |$$ |  $$ |
$$ |       $$  $$<  $$ |  $$ |$$ |\\$  /$$ |$$ |  $$ |
$$$$$$$$\\ $$  /\\$$\\ \\$$$$$$  |$$ | \\_/ $$ |\\$$$$$$$ |
\\________|\\__/  \\__| \\______/ \\__|     \\__| \\____$$ |
                                           $$\\   $$ |
                                           \\$$$$$$  |
                                            \\______/ 
        '''
    )

    print(
        '''
This script helps you to set the neutral pwm values for the steering motors.
You will iterate over all steering motors and set them to a neutral position.
The determined value is written to the config file.

Commands:
a - Decrease value for current pin
d - Increase value for current pin
q - Finish setting value for current pin

[Every command must be confirmed with ENTER]

ctrl+c - Exit script
------------------------------------------------------------------------------
        '''
    )

    if not os.path.exists(config_filename):
        print("exomy.yaml does not exist. Run config_motor_pins.py first.")
        exit()

    pwm = Adafruit_PCA9685.PCA9685(busnum=1)
    pwm_frequency = 50.0
    pwm.set_pwm_freq(pwm_frequency)

    steering_motor_pins = get_steering_motor_pins()
    pwm_neutral_dict = get_steering_pwm_neutral_values()

    for pin_name, pin_value in steering_motor_pins.items():
        pwm_neutral_name = pin_name.replace('pin_steer_', 'steer_pwm_neutral_')
        pwm_neutral_value = pwm_neutral_dict[pwm_neutral_name]

        print(f'Set {get_position_name(pin_name)} steering motor:\n')

        while True:
            pwm.set_pwm(pin_value, 0, pwm_neutral_value)
            time.sleep(0.1)

            print(f'Current value: {pwm_neutral_value}\n')

            cmd = input('q-set / a-decrease / d-increase\n')

            if cmd == 'q':
                print(f'PWM neutral value for {get_position_name(pin_name)} set.\n')
                break
            elif cmd == 'a':
                print('Decreased pwm neutral value')
                pwm_neutral_value -= 5
            elif cmd == 'd':
                print('Increased pwm neutral value')
                pwm_neutral_value += 5

        pwm_neutral_dict[pwm_neutral_name] = pwm_neutral_value

    update_config_file(pwm_neutral_dict)
    print("Finished configuration!!!")
