"""
test_controller.py

Standalone script to verify a PS5 DualSense (or PS4 DualShock) controller
is connected and to display live input values. No moteus/motor code here --
this is purely for confirming the controller connection and figuring out
which axis/button index corresponds to which physical control before wiring
it into motor control code.

Usage:
    python3 test_controller.py
"""

import pygame
import sys
import time


def main():
    pygame.init()
    pygame.joystick.init()

    joystick_count = pygame.joystick.get_count()
    if joystick_count == 0:
        print("No controller detected.")
        print("Make sure it's paired via Bluetooth (System Settings > Bluetooth)")
        print("and shows as connected before running this script again.")
        sys.exit(1)

    joystick = pygame.joystick.Joystick(0)
    joystick.init()

    print(f"Connected controller: {joystick.get_name()}")
    print(f"Axes: {joystick.get_numaxes()}")
    print(f"Buttons: {joystick.get_numbuttons()}")
    print(f"Hats (D-pad): {joystick.get_numhats()}")
    print()
    print("Move sticks / triggers and press buttons to see live values.")
    print("Press Ctrl+C to quit.")
    print()

    try:
        while True:
            pygame.event.pump()

            axes = [round(joystick.get_axis(i), 3) for i in range(joystick.get_numaxes())]
            buttons = [joystick.get_button(i) for i in range(joystick.get_numbuttons())]
            hats = [joystick.get_hat(i) for i in range(joystick.get_numhats())]

            # Only print buttons that are currently pressed, to keep output readable
            pressed = [i for i, val in enumerate(buttons) if val]

            # \r + end="" overwrites the same terminal line instead of scrolling forever
            line = f"Axes: {axes}  |  Pressed buttons: {pressed}  |  Hats: {hats}"
            print(f"\r{line}" + " " * 20, end="", flush=True)

            time.sleep(0.05)  # ~20Hz refresh, easy on the eyes

    except KeyboardInterrupt:
        print("\n\nExiting.")


if __name__ == "__main__":
    main()
    