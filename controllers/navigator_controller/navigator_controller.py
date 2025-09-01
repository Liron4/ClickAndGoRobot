"""
Webots Controller: Click and Go Navigation (Phase 1: Simple Movement - API CORRECTED)
Author: Gemini AI
Date: September 2025
"""

from controller import Robot, Mouse
import math

# --- פרמטרים וקבועים ---
TIME_STEP = 32
MAX_SPEED = 6.28

TARGET_RADIUS = 0.1
ANGLE_TOLERANCE = 0.05

# --- הגדרת הרובוט והרכיבים ---
robot = Robot()

# מנועים
left_motor = robot.getDevice('left_motor')
right_motor = robot.getDevice('right_motor')
left_motor.setPosition(float('inf'))
right_motor.setPosition(float('inf'))
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

# חיישנים
gps = robot.getDevice('gps')
compass = robot.getDevice('compass')
gps.enable(TIME_STEP)
compass.enable(TIME_STEP)

# עכבר
mouse = robot.getMouse()
mouse.enable(TIME_STEP)
mouse.enable3dPosition() # <-- תיקון קל בשם הפונקציה (Case sensitive)

# --- ניהול מצבים ומשתנים גלובליים ---
state = 'IDLE'
target_coords = None

print("Controller initialized. Click on the floor to set a target.")

# --- לולאה ראשית ---
while robot.step(TIME_STEP) != -1:
    # -----------------------------------------------------------------
    # שלב 1: תפיסה (Perception)
    # -----------------------------------------------------------------

    robot_pos = gps.getValues()
    robot_x, robot_z = robot_pos[0], robot_pos[2]

    compass_vec = compass.getValues()
    robot_angle = math.atan2(compass_vec[0], compass_vec[2])

    # --- התיקון המרכזי נמצא כאן ---
    mouse_state = mouse.getState()
    if mouse_state.left: # בודקים אם הכפתור השמאלי לחוץ
        
        # ניגשים לקואורדינטות ישירות דרך x, y, z
        mouse_x = mouse_state.x
        mouse_y = mouse_state.y
        mouse_z = mouse_state.z

        # ודא שהקואורדינטות תקינות (לפעמים הן יכולות להיות NaN)
        if not math.isnan(mouse_x):
            target_coords = [mouse_x, mouse_z] # לוקחים רק את X ו-Z
            print(f"New target set: X={target_coords[0]:.2f}, Z={target_coords[1]:.2f}")
            state = 'ROTATING'

    # -----------------------------------------------------------------
    # שלב 2: חשיבה ופעולה (Decision & Action)
    # -----------------------------------------------------------------

    if state == 'IDLE':
        left_motor.setVelocity(0.0)
        right_motor.setVelocity(0.0)

    elif state == 'ROTATING':
        if target_coords is None:
            state = 'IDLE'
            continue
            
        dx = target_coords[0] - robot_x
        dz = target_coords[1] - robot_z
        target_angle = math.atan2(dx, dz)

        angle_diff = target_angle - robot_angle
        if angle_diff > math.pi: angle_diff -= 2 * math.pi
        if angle_diff < -math.pi: angle_diff += 2 * math.pi

        if abs(angle_diff) < ANGLE_TOLERANCE:
            print("Rotation complete. Switching to DRIVING state.")
            state = 'DRIVING'
            left_motor.setVelocity(0.0)
            right_motor.setVelocity(0.0)
        else:
            turn_speed = max(0.5, min(1.0, abs(angle_diff))) * MAX_SPEED * 0.5
            if angle_diff > 0:
                left_motor.setVelocity(-turn_speed)
                right_motor.setVelocity(turn_speed)
            else:
                left_motor.setVelocity(turn_speed)
                right_motor.setVelocity(-turn_speed)

    elif state == 'DRIVING':
        if target_coords is None:
            state = 'IDLE'
            continue
            
        dx = target_coords[0] - robot_x
        dz = target_coords[1] - robot_z
        distance_to_target = math.sqrt(dx**2 + dz**2)

        if distance_to_target < TARGET_RADIUS:
            print("Target reached! Switching to IDLE state.")
            state = 'IDLE'
            target_coords = None
        else:
            left_motor.setVelocity(MAX_SPEED)
            right_motor.setVelocity(MAX_SPEED)