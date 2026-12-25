import csv
import os
import random

FIELDS = ["test_id", "lighting_condition", "hand_distance", "hand_side", "intended_key",
          "predicted_key", "click_detected", "latency_ms", "fps", "notes"]


class EvaluationSession:
    def __init__(self, targets, trials=20, lighting="", distance="", hand="", seed=None):
        rng = random.Random(seed)
        self.targets = [rng.choice(targets) for _ in range(trials)]
        self.conditions = {"lighting_condition": lighting, "hand_distance": distance,
                           "hand_side": hand}
        self.rows = []

    @property
    def done(self):
        return len(self.rows) >= len(self.targets)

    @property
    def target(self):
        return None if self.done else self.targets[len(self.rows)]

    def record(self, predicted, latency_ms=None, fps=None, clicked=True, notes=""):
        if self.done:
            return
        self.rows.append({
            "test_id": len(self.rows) + 1, **self.conditions, "intended_key": self.target,
            "predicted_key": predicted or "", "click_detected": int(clicked),
            "latency_ms": "" if latency_ms is None else round(latency_ms, 1),
            "fps": "" if fps is None else round(fps, 1), "notes": notes})

    def false_activation(self):
        if self.rows and self.rows[-1]["click_detected"]:
            row = self.rows.pop()
            self.false_rows = getattr(self, "false_rows", []) + [{**row, "notes": "false_activation"}]

    def summary(self):
        clicked = [r for r in self.rows if r["click_detected"]]
        correct = sum(r["intended_key"] == r["predicted_key"] for r in clicked)
        latencies = [r["latency_ms"] for r in clicked if r["latency_ms"] != ""]
        return {
            "trials": len(self.rows),
            "key_selection_accuracy": correct / len(clicked) if clicked else None,
            "missed_click_rate": (len(self.rows) - len(clicked)) / len(self.rows) if self.rows else None,
            "false_activations": len(getattr(self, "false_rows", [])),
            "mean_latency_ms": sum(latencies) / len(latencies) if latencies else None,
        }

    def save(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, FIELDS)
            writer.writeheader()
            false_rows = getattr(self, "false_rows", [])
            for number, row in enumerate(self.rows + false_rows, 1):
                writer.writerow({**row, "test_id": number})
