import cv2
import numpy as np
from config import HSV_LOWER, HSV_UPPER

class MotionAnalyzer:
    def __init__(self):
        self.prev_gray = None

    def analyze(self, frame):
        small = cv2.resize(frame, None, fx=0.5, fy=0.5)

        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv,
                           np.array(HSV_LOWER),
                           np.array(HSV_UPPER))
        arc_pixels = cv2.countNonZero(mask)
        arc_ratio = min(arc_pixels / 2000, 1.0)

        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)

        motion_ratio = 0

        if self.prev_gray is not None:
            diff = cv2.absdiff(self.prev_gray, gray)
            _, motion_mask = cv2.threshold(diff, 4, 255,
                                           cv2.THRESH_BINARY)
            motion_pixels = cv2.countNonZero(motion_mask)
            motion_ratio = min(motion_pixels / 700, 1.0)

        self.prev_gray = gray

        return arc_ratio, motion_ratio