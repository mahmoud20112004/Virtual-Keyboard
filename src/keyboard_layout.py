from dataclasses import dataclass


@dataclass(frozen=True)
class Key:
    label: str
    value: str
    kind: str
    x: float
    y: float
    width: float
    height: float

    def contains(self, px, py):
        return self.x <= px < self.x + self.width and self.y <= py < self.y + self.height


ROWS = {
    "en": ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"],
    "ar": ["ضصثقفغعهخحجد", "شسيبلاتنمكط", "ئءؤرىةوزظذ"],
}
SPECIAL = [("Space", " ", "space", 4), ("Backspace", "backspace", "backspace", 2),
           ("Enter", "enter", "enter", 1.5), ("Clear", "clear", "clear", 1.5),
           ("ع / EN", "language", "language", 1)]


def build_layout(language, width, height, gap=4):
    rows = ROWS[language]
    columns = max(len(row) for row in rows)
    unit, row_height = width / columns, height / (len(rows) + 1)
    keys = []
    for r, row in enumerate(rows):
        offset = (width - unit * len(row)) / 2
        for c, char in enumerate(row):
            keys.append(Key(char, char.lower(), "char", offset + c * unit + gap / 2,
                            r * row_height + gap / 2, unit - gap, row_height - gap))
    total = sum(item[3] for item in SPECIAL)
    x = 0.0
    for label, value, kind, weight in SPECIAL:
        w = width * weight / total
        keys.append(Key(label, value, kind, x + gap / 2, len(rows) * row_height + gap / 2,
                        w - gap, row_height - gap))
        x += w
    return keys
