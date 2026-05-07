import cv2
import mss
import numpy as np
import threading
import time

from abc import ABC

class ScreenRecorder(ABC):
    def __init__(self, region = None, fps: int = 20, output_file = "record.avi"):
        self.region = region or {"top": 0, "left": 0, "width": 1920, "height": 1080}
        self.fps = fps
        self.output_file = output_file
        self.recording = False
        self.thread = None

    def _record_loop(self):
        fourcc = cv2.VideoWriter_fourcc(*"XVID")
        out = cv2.VideoWriter(self.output_file, fourcc, self.fps, (self.region["width"], self.region["height"]))
        with mss.mss() as sct:
            while self.recording:
                img = np.array(sct.grab(self.region))
                frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                out.write(frame)
                time.sleep(1 / self.fps)

        out.release()

    def start(self):
        self.recording = True
        self.thread = threading.Thread(target=self._record_loop)
        self.thread.start()

    def stop(self):
        self.recording = False
        if self.thread:
            self.thread.join()