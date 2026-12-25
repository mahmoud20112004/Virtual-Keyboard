"""Single-image inference with the exported model."""
import config
from model.preprocess import landmark_features, mirror
from src.hand_tracker import HandTracker


def inference(data, model_path=config.MODEL_PATH):
    """data: BGR image (numpy array). Returns one dict per detected hand."""
    tracker = HandTracker(model_path)
    try:
        hands = tracker.detect(mirror(data), 0)
    finally:
        tracker.close()
    results = []
    for hand in hands:
        ratio = landmark_features(hand.points)["pinch_ratio"]
        results.append({"side": hand.side, "confidence": hand.score, "points": hand.points,
                        "pinch_ratio": ratio, "pinched": ratio < config.PINCH_ON})
    return results
