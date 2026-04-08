class Stroke:
    def __init__(self, color, size):
        self.points = []
        self.color = color
        self.size = size

    def add(self, pt):
        self.points.append(pt)


class Shape:
    def __init__(self, shape_type, start, end, color, size):
        self.type = shape_type
        self.start = start
        self.end = end
        self.color = color
        self.size = size