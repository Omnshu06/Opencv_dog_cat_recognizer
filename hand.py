import cv2
import mediapipe as mp
import pyautogui
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Initialize mediapipe hand module
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Get screen size
screen_w, screen_h = pyautogui.size()

# Volume control initialization
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume.iid, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
vol_range = volume.GetVolumeRange()
min_vol, max_vol = vol_range[0], vol_range[1]

# OpenCV camera capture
cap = cv2.VideoCapture(0)

def get_distance(x1, y1, x2, y2):
    return ((x2 - x1)*2 + (y2 - y1)**2)**0.5

while True:
    success, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmark in results.multi_hand_landmarks:
            lm_list = []
            for id, lm in enumerate(hand_landmark.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append((cx, cy))

            # Draw landmarks
            mp_draw.draw_landmarks(frame, hand_landmark, mp_hands.HAND_CONNECTIONS)

            if lm_list:
                # Mouse Control - Move cursor with index finger
                x1, y1 = lm_list[8]  # Index tip
                x2, y2 = lm_list[12] # Middle tip

                # Move mouse
                screen_x = np.interp(x1, (0, w), (0, screen_w))
                screen_y = np.interp(y1, (0, h), (0, screen_h))
                pyautogui.moveTo(screen_x, screen_y)

                # Click detection (index & middle close)
                distance = get_distance(x1, y1, x2, y2)
                if distance < 40:
                    pyautogui.click()
                    cv2.putText(frame, 'Click!', (cx, cy-30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

                # Volume control - Thumb tip and Index tip
                x_thumb, y_thumb = lm_list[4]
                vol_dist = get_distance(x_thumb, y_thumb, x1, y1)
                vol = np.interp(vol_dist, [20, 200], [min_vol, max_vol])
                volume.SetMasterVolumeLevel(vol, None)
                cv2.putText(frame, f'Vol: {int(np.interp(vol_dist, [20, 200], [0, 100]))}%', (10, 70),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Hand Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()