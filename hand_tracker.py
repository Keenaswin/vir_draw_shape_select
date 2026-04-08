import cv2
import mediapipe as mp
import math

class HandTracker:
    TIP_IDS = [4, 8, 12, 16, 20]
    MCP_IDS = [2, 5, 9, 13, 17]

    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(max_num_hands=1)
        self.results = None
        self.landmarks = []

    def find_hands(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb)

        if self.results.multi_hand_landmarks:
            for hand in self.results.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand, self.mp_hands.HAND_CONNECTIONS)

        return frame

    def get_landmarks(self, frame):
        self.landmarks = []
        if self.results and self.results.multi_hand_landmarks:
            h, w, _ = frame.shape
            for lm in self.results.multi_hand_landmarks[0].landmark:
                self.landmarks.append((int(lm.x * w), int(lm.y * h)))

    def fingers_up(self):
        if len(self.landmarks) < 21:
            return [0,0,0,0,0]

        fingers = []

        fingers.append(self.landmarks[4][0] > self.landmarks[3][0])

        for tip, mcp in zip(self.TIP_IDS[1:], self.MCP_IDS[1:]):
            fingers.append(self.landmarks[tip][1] < self.landmarks[mcp][1])

        return fingers

    def index_tip(self):
        return self.landmarks[8] if len(self.landmarks) >= 9 else None

    def middle_tip(self):
        return self.landmarks[12] if len(self.landmarks) >= 13 else None

    def is_pinch(self):
        if len(self.landmarks) < 9:
            return False
        x1,y1 = self.landmarks[4]
        x2,y2 = self.landmarks[8]
        return math.hypot(x2-x1, y2-y1) < 40