"""Preprocessing shared by the notebook and inference."""
import cv2

from src.pinch_detector import pinch_ratio


def mirror(image_bgr):
    """Mirror the frame, as the live app does."""
    return cv2.flip(image_bgr, 1)


def landmark_features(points):
    """Scale-independent feature: thumb-index distance / palm length."""
    return {"pinch_ratio": pinch_ratio(points)}
