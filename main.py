import cv2
import numpy as np
import os
import time
from gesture_module import GestureController
from puzzle_module import create_puzzle

# Constants
WIDTH, HEIGHT = 1280, 720
GRID_SIZE = 3
CHARACTERS = [
    ("Naruto Uzumaki", "assets/naruto.png"),
    ("Sasuke Uchiha", "assets/sasuke.png"),
    ("Hinata Hyuga", "assets/hinata.png"),
    ("Eren Yeager", "assets/eren.png"),
    ("Mikasa Ackerman", "assets/mikasa.png"),
]

class AnimePuzzleGame:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, WIDTH)
        self.cap.set(4, HEIGHT)
        self.detector = GestureController()
        
        self.score = 0
        self.level = 0
        self.selected_piece = None
        self.pieces = []
        
        self.load_level()

    def load_level(self):
        """Loads assets for the current level and creates the puzzle segments."""
        if self.level >= len(CHARACTERS):
            return
        
        name, path = CHARACTERS[self.level]
        
        if os.path.exists(path):
            img = cv2.imread(path)
            # Ensure 450x450 so each 3x3 piece is exactly 150x150
            img = cv2.resize(img, (450, 450))
        else:
            # Emergency fallback if image is missing
            print(f"Error: {path} not found!")
            img = np.zeros((450, 450, 3), np.uint8)
            cv2.putText(img, "IMAGE NOT FOUND", (50, 225), 1, 2, (0,0,255), 3)

        # Pieces on the left, Target Grid starts at X=800 (Right side)
        self.pieces = create_puzzle(img, grid_size=GRID_SIZE, offset_x=800, offset_y=150)
        self.selected_piece = None

    def run(self):
        while True:
            success, frame = self.cap.read()
            if not success:
                break
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process Hand Tracking
            lm_list = self.detector.get_landmarks(frame)
            gesture = self.detector.get_gesture(lm_list)

            # --- DRAW TARGET GRID BACKGROUND ---
            # Draws a dark box where the pieces should be dropped
            cv2.rectangle(frame, (800, 150), (1250, 600), (30, 30, 30), -1)
            for i in range(GRID_SIZE + 1):
                # Horizontal grid lines
                cv2.line(frame, (800, 150 + i*150), (1250, 150 + i*150), (100, 100, 100), 1)
                # Vertical grid lines
                cv2.line(frame, (800 + i*150, 150), (800 + i*150, 600), (100, 100, 100), 1)

            # --- ACCURACY LOGIC: PINCH & DRAG ---
            if lm_list:
                # Get coordinates for Index Tip (8) and Thumb Tip (4)
                ix, iy = lm_list[8][1], lm_list[8][2]
                tx, ty = lm_list[4][1], lm_list[4][2]
                
                # Accuracy Improvement: Calculate the Center of the pinch
                cx, cy = (ix + tx) // 2, (iy + ty) // 2
                
                # Draw a small circle at the pinch point for visual feedback
                cv2.circle(frame, (cx, cy), 10, (0, 255, 255), -1)

                if gesture == "PINCH":
                    if self.selected_piece is None:
                        # Check which piece is being pinched (check top-most first)
                        for p in reversed(self.pieces):
                            if not p.is_locked:
                                # Hitbox detection with 20px extra accuracy buffer
                                if p.pos[0]-20 < cx < p.pos[0]+p.size+20 and \
                                   p.pos[1]-20 < cy < p.pos[1]+p.size+20:
                                    self.selected_piece = p
                                    break
                    
                    # Smoothly update position of the held piece
                    if self.selected_piece:
                        self.selected_piece.update_pos(cx, cy)
                
                # Release the piece if not pinching
                elif gesture in ["FIST", "OPEN", "NONE"]:
                    if self.selected_piece:
                        self.selected_piece.check_snap()
                        self.selected_piece = None

            # --- RENDER PIECES ---
            locked_count = 0
            for p in self.pieces:
                # Ensure piece stays within screen bounds
                p.pos[0] = max(0, min(p.pos[0], WIDTH - p.size))
                p.pos[1] = max(0, min(p.pos[1], HEIGHT - p.size))
                
                p.draw(frame, is_selected=(p == self.selected_piece))
                if p.is_locked:
                    locked_count += 1

            # --- UI PANEL ---
            curr_name = CHARACTERS[self.level][0]
            # Draw a dark bar at the top
            cv2.rectangle(frame, (0,0), (WIDTH, 70), (20,20,20), -1)
            cv2.putText(frame, f"CHARACTER: {curr_name.upper()}", (30, 45), 1, 2, (255, 255, 0), 2)
            cv2.putText(frame, f"SCORE: {self.score}", (1050, 45), 1, 2, (0, 255, 0), 2)
            
            # Bottom Instruction bar
            cv2.rectangle(frame, (0, HEIGHT-50), (WIDTH, HEIGHT), (20,20,20), -1)
            cv2.putText(frame, f"GESTURE: {gesture} | PINCH TO DRAG | FIST/OPEN TO DROP", (320, 705), 1, 1.2, (200, 200, 200), 1)

            # --- PROGRESSION LOGIC ---
            if locked_count == GRID_SIZE**2:
                self.score += 1
                self.level += 1
                if self.level < len(CHARACTERS):
                    cv2.putText(frame, "LEVEL COMPLETE!", (420, 360), 1, 4, (0, 255, 0), 4)
                    cv2.imshow("AI Anime Puzzle", frame)
                    cv2.waitKey(2000)
                    self.load_level()
                else:
                    # Final Victory Screen
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (0,0), (WIDTH, HEIGHT), (0,0,0), -1)
                    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
                    cv2.putText(frame, "YOU FINISHED ALL PUZZLES!", (220, 320), 1, 3, (0, 255, 0), 4)
                    cv2.putText(frame, "GOOD JOB BUDDY!", (430, 420), 1, 3, (0, 255, 255), 4)
                    cv2.imshow("AI Anime Puzzle", frame)
                    cv2.waitKey(5000)
                    break

            cv2.imshow("AI Anime Puzzle", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    game = AnimePuzzleGame()
    game.run()