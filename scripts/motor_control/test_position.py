"""
controller_motor_control.py

Drive a single moteus-controlled motor using a PS5 (or PS4) controller's
left stick, connected via the mjbots fdcanusb adapter.

BEFORE RUNNING:
  - Close tview if it's open (it and this script can't both hold the
    fdcanusb device at the same time).
  - Confirm the controller/motor pair is already calibrated.
  - Confirm your safety limits (servo.max_current_A, servopos.position_min/max,
    servo.default_accel_limit) are already set and saved via `conf write` in tview --
    this script does NOT set them, it relies on whatever is already on the
    controller as a hard backstop.
  - Start with MAX_TORQUE low. Raise it only once you trust the behavior.
  - Know your kill button (mapped below) before you start moving the stick.

Usage:
    python3 controller_motor_control.py
"""

import asyncio
import pygame
import moteus

# ---- Configuration -- adjust these for your setup ----
CAN_ID = 1              # moteus CAN ID for the controller you're driving
MAX_TORQUE = 1.0         # Nm -- start LOW, raise once behavior is confirmed safe
VELOCITY_SCALE = 5.0     # rev/s at full stick deflection
DEADZONE = 0.1           # ignore stick noise below this magnitude
LOOP_HZ = 50             # command rate
STICK_AXIS = 0           # left stick X -- confirm with test_controller.py
KILL_BUTTON = 0          # X button


async def main():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("No controller detected. Connect/pair it first.")
        return

    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"Using controller: {joystick.get_name()}")

    transport = moteus.Fdcanusb()
    c = moteus.Controller(id=CAN_ID, transport=transport)

    # Always start from a clean, fault-free idle state
    await c.set_stop()
    print(f"Controller {CAN_ID} ready. Move the left stick to command velocity.")
    print(f"Press button {KILL_BUTTON} at any time to stop.")
    print("Ctrl+C to exit.")

    period = 1.0 / LOOP_HZ

    try:
        while True:
            pygame.event.pump()

            if joystick.get_button(KILL_BUTTON):
                await c.set_stop()
                await asyncio.sleep(period)
                continue

            axis_val = joystick.get_axis(STICK_AXIS)
            if abs(axis_val) < DEADZONE:
                axis_val = 0.0

            velocity_cmd = axis_val * VELOCITY_SCALE

            result = await c.set_position(
                position=float("nan"),   # nan = velocity-only, no position target
                velocity=velocity_cmd,
                maximum_torque=MAX_TORQUE,
                query=True,
            )

            if result is not None:
                pos = result.values.get(moteus.Register.POSITION, float("nan"))
                torque = result.values.get(moteus.Register.TORQUE, float("nan"))
                fault = result.values.get(moteus.Register.FAULT, 0)
                print(
                    f"\rvel_cmd={velocity_cmd:+.2f} rev/s  pos={pos:+.3f} rev  "
                    f"torque={torque:+.2f} Nm  fault={fault}   ",
                    end="",
                    flush=True,
                )

            await asyncio.sleep(period)

    except KeyboardInterrupt:
        print("\n\nStopping.")
    finally:
        await c.set_stop()
        print("Motor stopped.")


if __name__ == "__main__":
    asyncio.run(main())