def map_to_area(point, area, width, height):
    x1, y1, x2, y2 = area
    u = min(max((point[0] - x1) / (x2 - x1), 0.0), 1.0)
    v = min(max((point[1] - y1) / (y2 - y1), 0.0), 1.0)
    return u * (width - 1), v * (height - 1)


class Smoother:
    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self._last = None

    def update(self, point):
        if self._last is None:
            self._last = point
        else:
            a = min(max(self.alpha, 0.05), 1.0)
            self._last = tuple(a * new + (1 - a) * old for new, old in zip(point, self._last))
        return self._last

    def reset(self):
        self._last = None
