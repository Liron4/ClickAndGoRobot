"""
Webots Controller: Click and Go (Corrected Proportional Rotation)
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
mouse.enable3dPosition()

# --- ניהול מצבים ומשתנים גלובליים ---
state = 'IDLE'
target_coords = None

print("Controller initialized. Click on the floor to set a target.")
print("Operating on X-Y ground plane (Z is up).")

# --- לולאה ראשית ---
while robot.step(TIME_STEP) != -1:
    # -----------------------------------------------------------------
    # שלב 1: תפיסה (Perception)
    # -----------------------------------------------------------------
    robot_pos = gps.getValues()
    robot_x, robot_y = robot_pos[0], robot_pos[1]

    compass_vec = compass.getValues()
    robot_angle = math.atan2(compass_vec[1], compass_vec[0])

    mouse_state = mouse.getState()
    if mouse_state.left:
        mouse_x, mouse_y = mouse_state.x, mouse_state.y
        if not math.isnan(mouse_x):
            target_coords = [mouse_x, mouse_y]
            print(f"New target set: X={target_coords[0]:.2f}, Y={target_coords[1]:.2f}")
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
        dy = target_coords[1] - robot_y
        target_angle = math.atan2(dy, dx)
        
        angle_diff = target_angle - robot_angle
        if angle_diff > math.pi: angle_diff -= 2 * math.pi
        if angle_diff < -math.pi: angle_diff += 2 * math.pi

        if abs(angle_diff) < ANGLE_TOLERANCE:
            print("Rotation complete. Switching to DRIVING state.")
            state = 'DRIVING'
            left_motor.setVelocity(0.0)
            right_motor.setVelocity(0.0)
        else:
            # --- התיקון הקריטי נמצא כאן ---
            # מהירות הסיבוב פרופורציונלית למרחק מהיעד
            # ככל שההפרש (angle_diff) קטן יותר, כך המהירות תהיה נמוכה יותר
            turn_gain = 2.0  # מקדם הגבר, אפשר לשחק איתו
            turn_speed = abs(angle_diff) * turn_gain
            
            # הגבלת המהירות המקסימלית כדי שהרובוט לא יסתובב מהר מדי
            turn_speed = min(MAX_SPEED * 0.5, turn_speed)

            if angle_diff > 0: # שמאלה
                left_motor.setVelocity(-turn_speed)
                right_motor.setVelocity(turn_speed)
            else: # ימינה
                left_motor.setVelocity(turn_speed)
                right_motor.setVelocity(-turn_speed)

    elif state == 'DRIVING':
        if target_coords is None:
            state = 'IDLE'
            continue
            
        dx = target_coords[0] - robot_x
        dy = target_coords[1] - robot_y
        distance_to_target = math.sqrt(dx**2 + dy**2)

        if distance_to_target < TARGET_RADIUS:
            print("Target reached! Switching to IDLE state.")
            state = 'IDLE'
            target_coords = None
        else:
            left_motor.setVelocity(MAX_SPEED)
            right_motor.setVelocity(MAX_SPEED)