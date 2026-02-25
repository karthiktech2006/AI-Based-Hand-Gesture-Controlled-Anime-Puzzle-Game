import cv2
import mediapipe as mp
import numpy as np

class GestureController:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils

    def get_landmarks(self, frame):
        """Extracts hand landmarks and returns them as a list of coordinates."""
        results = self.hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        lm_list = []
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                # Draw landmarks on the frame for debugging
                self.mp_draw.draw_landmarks(frame, hand_lms, self.mp_hands.HAND_CONNECTIONS)
                for id, lm in enumerate(hand_lms.landmark):
                    h, w, c = frame.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])
        return lm_list

    def get_gesture(self, lm_list):
        """Determines the gesture: PINCH, FIST, or OPEN."""
        if not lm_list:
            return "NONE"

        # 1. PINCH: Index Tip (8) and Thumb Tip (4) are very close
        x1, y1 = lm_list[8][1], lm_list[8][2]
        x2, y2 = lm_list[4][1], lm_list[4][2]
        distance = np.hypot(x2 - x1, y2 - y1)
        
        # 2. FIST: Check if fingers are curled in (Tips are below middle joints)
        # Tips: 8, 12, 16, 20 | Joints: 6, 10, 14, 18
        fingers_open = []
        for tip, joint in zip([8, 12, 16, 20], [6, 10, 14, 18]):
            if lm_list[tip][2] < lm_list[joint][2]:
                fingers_open.append(True)
            else:
                fingers_open.append(False)

        if distance < 40:
            return "PINCH"
        elif all(not f for f in fingers_open):
            return "FIST"
        elif all(f for f in fingers_open):
            return "OPEN"
        else:
            return "NONE"