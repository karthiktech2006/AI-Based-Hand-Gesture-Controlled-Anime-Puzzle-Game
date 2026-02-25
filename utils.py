import cv2
import numpy as np

def draw_ui_panel(frame, character_name, score, gesture):
    """Draws a professional UI overlay on the frame."""
    # Top Bar (Translucent)
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (1280, 80), (20, 20, 20), -1)
    
    # Apply transparency
    alpha = 0.6
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    # Text Elements
    cv2.putText(frame, f"TARGET: {character_name.upper()}", (30, 50), 
                cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 255), 2)
    
    cv2.putText(frame, f"SCORE: {score}", (1050, 50), 
                cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0), 2)

    # Status Bar at the bottom
    cv2.putText(frame, f"CURRENT GESTURE: {gesture}", (30, 700), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

def show_level_transition(frame, level_num):
    """Darkens the screen briefly for level transitions."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (1280, 720), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    cv2.putText(frame, f"PREPARING LEVEL {level_num}...", (400, 360), 
                cv2.FONT_HERSHEY_DUPLEX, 1.5, (255, 255, 255), 3)

def create_shadow_effect(frame, pieces):
    """Optional: Draws a faint 'ghost' image of correctly placed pieces 
    on the grid to help the user."""
    for p in pieces:
        if not p.is_locked:
            # Draw a very transparent version of the image segment at the target
            tx, ty = p.correct_pos
            roi = frame[ty:ty+p.size, tx:tx+p.size]
            ghost = cv2.addWeighted(roi, 0.8, p.img, 0.2, 0)
            frame[ty:ty+p.size, tx:tx+p.size] = ghost