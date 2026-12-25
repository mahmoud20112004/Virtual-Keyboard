import os
import sys
import urllib.request

import config

URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
       "hand_landmarker/float16/1/hand_landmarker.task")


def main():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), config.MODEL_PATH)
    if os.path.exists(path):
        print("Model already present.")
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        urllib.request.urlretrieve(URL, path + ".part")
        os.replace(path + ".part", path)
    except OSError as error:
        print("Download failed:", error)
        print("Download this file in your browser and save it as", path)
        print(URL)
        return 1
    print("Model saved:", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
