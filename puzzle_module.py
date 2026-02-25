import cv2
import numpy as np
import random

class PuzzlePiece:
    def __init__(self, img_segment, correct_pos, current_pos, size):
        self.img = img_segment
        self.correct_pos = correct_pos  # The target (x, y) on the right grid
        self.pos = list(current_pos)    # The current floating (x, y)
        self.size = size
        self.is_locked = False
        # Smoothing factor: 0.3 means the piece moves 30% of the distance to your hand every frame.
        # This prevents flickering if the hand tracking is slightly unstable.
        self.smoothing = 0.3 

    def update_pos(self, target_x, target_y):
        """Calculates smooth movement toward the hand center."""
        if not self.is_locked:
            # We want the center of the piece to follow the pinch center
            tx = target_x - self.size // 2
            ty = target_y - self.size // 2
            
            # Smooth movement formula (Linear Interpolation)
            self.pos[0] = int(self.pos[0] + (tx - self.pos[0]) * self.smoothing)
            self.pos[1] = int(self.pos[1] + (ty - self.pos[1]) * self.smoothing)

    def check_snap(self, threshold=50):
        """Checks if the piece is close enough to its target slot to 'snap' in."""
        dist = np.sqrt((self.pos[0] - self.correct_pos[0])**2 + 
                       (self.pos[1] - self.correct_pos[1])**2)
        if dist < threshold:
            self.pos = list(self.correct_pos)
            self.is_locked = True
            return True
        return False

    def draw(self, frame, is_selected=False):
        """Draws the piece with a puzzle-like border style."""
        x, y = self.pos
        # Place the image segment on the frame
        frame[y:y+self.size, x:x+self.size] = self.img
        
        # Determine border color based on state
        if is_selected:
            color = (0, 255, 0) # Bright green when dragging
            thickness = 3
        elif self.is_locked:
            color = (0, 200, 0) # Dark green when correctly placed
            thickness = 1
        else:
            color = (255, 255, 255) # White when loose
            thickness = 2
            
        cv2.rectangle(frame, (x, y), (x+self.size, y+self.size), color, thickness)

def create_puzzle(image, grid_size=3, offset_x=800, offset_y=150):
    """Slices the image into a 3x3 grid and randomizes starting positions."""
    h, w, _ = image.shape
    p_size = h // grid_size
    pieces = []
    
    for i in range(grid_size):
        for j in range(grid_size):
            # Crop the piece from the original image
            y1, y2 = i * p_size, (i + 1) * p_size
            x1, x2 = j * p_size, (j + 1) * p_size
            segment = image[y1:y2, x1:x2]
            
            # This is where the piece SHOULD end up (Right side grid)
            target_x = offset_x + (j * p_size)
            target_y = offset_y + (i * p_size)
            
            # This is where the piece STARTS (Randomized on the left side)
            start_x = random.randint(50, 350)
            start_y = random.randint(100, 500)
            
            pieces.append(PuzzlePiece(segment, (target_x, target_y), (start_x, start_y), p_size))
    
    # Shuffle the list so pieces overlap randomly
    random.shuffle(pieces)
    return pieces