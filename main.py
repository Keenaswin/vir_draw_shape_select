import cv2
import numpy as np
import time

from hand_tracker import HandTracker
from models import Stroke, Shape
from utils import draw_toolbar, draw_shapes, COLORS, SHAPES

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
tracker = HandTracker()

strokes = []
shapes = []

current_stroke = None
current_shape = None

history = []

offset = [0,0]
pan_prev = None

mode = "idle"
shape_mode = None

last_undo = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame,1)

    tracker.find_hands(frame)
    tracker.get_landmarks(frame)

    fingers = tracker.fingers_up()
    pinch = tracker.is_pinch()

    index = tracker.index_tip()

    # ---------------- MODE ----------------
    if pinch:
        mode = "pan"
    elif fingers[1] and not fingers[2]:
        mode = "draw"
    elif fingers[1] and fingers[2]:
        mode = "shape"
    elif fingers == [0,1,1,1,0]:
        if time.time() - last_undo > 1:
            if history:
                strokes, shapes = history.pop()
            last_undo = time.time()
    else:
        mode = "idle"
        current_stroke = None
        current_shape = None

    # ---------------- PAN ----------------
    if mode == "pan" and index:
        if pan_prev:
            dx = index[0] - pan_prev[0]
            dy = index[1] - pan_prev[1]
            offset[0] += dx
            offset[1] += dy
        pan_prev = index
    else:
        pan_prev = None

    # ---------------- DRAW ----------------
    if mode == "draw" and index:
        if current_stroke is None:
            history.append((strokes.copy(), shapes.copy()))
            current_stroke = Stroke((0,0,255), 5)
            strokes.append(current_stroke)

        current_stroke.add((index[0]-offset[0], index[1]-offset[1]))

    # ---------------- SHAPES ----------------
    if mode == "shape" and index:
        if shape_mode is None:
            shape_mode = "rect"

        if current_shape is None:
            history.append((strokes.copy(), shapes.copy()))
            current_shape = Shape(shape_mode,
                                  (index[0]-offset[0], index[1]-offset[1]),
                                  (index[0]-offset[0], index[1]-offset[1]),
                                  (0,255,0), 3)
            shapes.append(current_shape)
        else:
            current_shape.end = (index[0]-offset[0], index[1]-offset[1])

    # ---------------- RENDER ----------------
    canvas = np.zeros_like(frame)

    for s in strokes:
        for i in range(1,len(s.points)):
            p1 = (s.points[i-1][0]+offset[0], s.points[i-1][1]+offset[1])
            p2 = (s.points[i][0]+offset[0], s.points[i][1]+offset[1])
            cv2.line(canvas, p1, p2, s.color, s.size)

    draw_shapes(canvas, shapes, offset)

    frame = cv2.addWeighted(frame,1,canvas,1,0)

    draw_toolbar(frame, shape_mode)

    cv2.imshow("AI Painter", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()