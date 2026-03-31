import mss
import numpy as np
import cv2
import pygetwindow as gw
import time

def get_game_window(title="Lara Croft"):
    try:
        with mss.mss() as sct:
            window = gw.getWindowsWithTitle(title)[0]
            active = gw.getActiveWindow()

            if window.isMinimized:
                window.restore()
                time.sleep(1)  # Wait for the window to restore
            
            if active.title != window.title:
                window.activate()
                time.sleep(1) # Wait for the window to become active
            
            monitor = {
                "top": window.top+60,
                "left": window.left+8,
                "width": window.width-16,
                "height": window.height-60
            }

        return monitor
    
    except Exception as e:
        print(f"Error finding game window: {e}")
        return None

def get_frame(monitor, greyscale=False):
    try:
        color_mode = cv2.COLOR_BGR2GRAY if greyscale else cv2.COLOR_BGR2RGB

        with mss.mss() as sct:
            img = np.array(sct.grab(monitor))
            frame = cv2.cvtColor(img, color_mode)
            return frame
    
    except Exception as e:
        print(f"Error capturing frame: {e}")
        return None

def is_black_screen(frame, pixel_threshold=20, ratio=0.98):
    # Ensure all channels are below threshold
    dark_pixels = np.all(frame < pixel_threshold, axis=-1).sum()
    total_pixels = frame.shape[0] * frame.shape[1]

    return (dark_pixels / total_pixels) > ratio

def crop_bar(frame, box):
    x, y, w, h = box
    return frame[y:y+h, x:x+w]

def get_bar_health(bar, color_ranges, direction="ltr"):
    """
    bar: cropped image of health bar (RGB)
    color_ranges: list of (lower, upper) HSV tuples
    direction: "ltr" or "rtl"
    """

    hsv = cv2.cvtColor(bar, cv2.COLOR_RGB2HSV)

    # Combine all masks (multi-color support)
    mask_total = np.zeros(bar.shape[:2], dtype=np.uint8)

    for lower, upper in color_ranges:
        mask = cv2.inRange(hsv, lower, upper)
        mask_total = cv2.bitwise_or(mask_total, mask)

    # Column-wise detection
    col_sum = np.sum(mask_total > 0, axis=0)
    filled_cols = np.where(col_sum > 0)[0]

    if len(filled_cols) == 0:
        return 0.0

    width = mask_total.shape[1]

    if direction == "ltr":
        return filled_cols[-1] / width * 100
    else:  # rtl
        return (width - filled_cols[0]) / width * 100

def resize_frame(frame, width=256, height=256):
    return cv2.resize(frame, (width, height))

def transpose_frame(frame):
    return np.transpose(frame, (2, 0, 1))
