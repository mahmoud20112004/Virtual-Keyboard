import argparse
import os
import sys
import time

import cv2

WINDOW = "Camera Test - press Q to quit"


def open_camera(index):
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF] if os.name == "nt" else [cv2.CAP_ANY]
    for backend in backends:
        capture = cv2.VideoCapture(index, backend)
        if capture.isOpened():
            capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            ok, frame = capture.read()
            if ok:
                return capture, frame
        capture.release()
    return None, None


def main():
    parser = argparse.ArgumentParser(description="Show live webcam video.")
    parser.add_argument("--camera", type=int, default=0, help="camera index (default 0)")
    args = parser.parse_args()

    print("Python", sys.version.split()[0], "| OpenCV", cv2.__version__)
    capture, frame = open_camera(args.camera)
    if capture is None:
        print(f"ERROR: could not read from camera {args.camera}.")
        print("Check Windows camera privacy settings, close other apps using it,")
        print("or try: camera_test.py --camera 1")
        return 1

    print("Resolution:", frame.shape[1], "x", frame.shape[0])
    frames, start = 0, time.perf_counter()
    try:
        while True:
            cv2.imshow(WINDOW, cv2.flip(frame, 1))
            frames += 1
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
            ok, frame = capture.read()
            if not ok:
                print("ERROR: camera stopped delivering frames.")
                return 1
    finally:
        elapsed = time.perf_counter() - start
        capture.release()
        cv2.destroyAllWindows()
        if frames and elapsed > 0:
            print(f"Frames: {frames} | Duration: {elapsed:.1f}s | Average FPS: {frames / elapsed:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
