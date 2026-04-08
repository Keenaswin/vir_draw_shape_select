import cv2

COLORS = {
    "Red": (0,0,255),
    "Blue": (255,0,0),
    "Green": (0,255,0),
}

SHAPES = ["rect", "circle", "line", "triangle", "ellipse"]

def draw_toolbar(frame, selected_shape):
    y = 10
    for shape in SHAPES:
        color = (200,200,200) if shape != selected_shape else (0,255,255)
        cv2.putText(frame, shape, (10,y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y += 30

def draw_shapes(canvas, shapes, offset):
    ox, oy = offset

    for sh in shapes:
        p1 = (sh.start[0]+ox, sh.start[1]+oy)
        p2 = (sh.end[0]+ox, sh.end[1]+oy)

        if sh.type == "rect":
            cv2.rectangle(canvas, p1, p2, sh.color, sh.size)

        elif sh.type == "circle":
            r = int(((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)**0.5)
            cv2.circle(canvas, p1, r, sh.color, sh.size)

        elif sh.type == "line":
            cv2.line(canvas, p1, p2, sh.color, sh.size)

        elif sh.type == "triangle":
            pts = [p1, (p2[0],p1[1]), p2]
            cv2.polylines(canvas, [np.array(pts)], True, sh.color, sh.size)

        elif sh.type == "ellipse":
            center = p1
            axes = (abs(p2[0]-p1[0]), abs(p2[1]-p1[1]))
            cv2.ellipse(canvas, center, axes, 0, 0, 360, sh.color, sh.size)