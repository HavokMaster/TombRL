from vision import get_frame, get_game_window, is_black_screen, crop_bar, get_bar_health
import cv2
import numpy as np
import time


#Bar positions and color ranges
LARA_BAR = (60, 60, 380, 10)     # (x, y, w, h)
TREX_BAR = (850, 60, 380, 10)

# Lara (cyan)
lara_ranges = [
    (np.array([80, 50, 50]), np.array([140, 255, 255]))
]

# T-Rex (yellow + red)
trex_ranges = [
    (np.array([20, 100, 100]), np.array([35, 255, 255])),   # yellow
    (np.array([0, 120, 120]), np.array([10, 255, 255])),    # red low
    (np.array([170, 120, 120]), np.array([180, 255, 255])),  # red high
    (np.array([10, 120, 120]), np.array([20, 255, 255])), # orange
]

while True:
    time.sleep(1) # Adjust the sleep time as needed
    monitor = get_game_window()
    frame = get_frame(monitor)

    if frame is not None:
        print("Frame shape:", frame.shape)
        if is_black_screen(frame):
            print("Black screen detected, skipping frame.")
            continue

        lara_bar = crop_bar(frame, LARA_BAR)
        trex_bar = crop_bar(frame, TREX_BAR)

        # Convert the bar to range 0-100
        lara_health = get_bar_health(lara_bar, lara_ranges, "ltr")
        trex_health = get_bar_health(trex_bar, trex_ranges, "rtl")
        if lara_health == 0 and trex_health == 0:
            print("Both health bars are empty, skipping frame.")
            continue

        print(f"Lara Health: {lara_health:.2f}%")
        print(f"T-Rex Health: {trex_health:.2f}%")
    else:
        print("Failed to capture frame.")