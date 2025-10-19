import cv2
import sys
import mediapipe as mp
import pyautogui
import time
import math


mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


def open_camera(preferred_indices=(0, 1, 2, 3)):
    """Try to open a camera from a list of indices. Return (cap, index) or (None, None)."""
    for idx in preferred_indices:
        try:
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        except Exception:
            cap = cv2.VideoCapture(idx)

        if cap is not None and cap.isOpened():
            try:
                backend = cap.getBackendName()
            except Exception:
                backend = 'unknown'
            print(f"Opened camera index {idx} (backend: {backend})")
            return cap, idx

        try:
            cap.release()
        except Exception:
            pass

    return None, None


def fingers_up(hand_landmarks):
    """Return a list of 5 elements (thumb..pinky) where 1 means finger up, 0 down.
    Uses relative y positions of tip vs pip for fingers (works for upright hands).
    """
    tips = [4, 8, 12, 16, 20]
    fingers = []
    # Thumb: compare x coordinates for thumb openness (handedness ignored here)
    try:
        thumb_tip = hand_landmarks.landmark[4]
        thumb_ip = hand_landmarks.landmark[3]
        fingers.append(1 if thumb_tip.x < thumb_ip.x else 0)
    except Exception:
        fingers.append(0)

    for tip in tips[1:]:
        try:
            fingers.append(1 if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y else 0)
        except Exception:
            fingers.append(0)

    return fingers


def main():
    cap, idx = open_camera()
    if cap is None:
        print("Cannot open any camera. Exiting.")
        sys.exit(1)

    screen_width, screen_height = pyautogui.size()
    prev_x, prev_y = 0, 0
    smoothening = 7
    click_times = []
    freeze_cursor = False

    window_name = "hand mouse"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7) as hands:
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Can't receive frame. Exiting...")
                    break

                frame = cv2.flip(frame, 1)
                h, w, _ = frame.shape
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)

                if result.multi_hand_landmarks:
                    hand_landmarks = result.multi_hand_landmarks[0]
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    # Get index fingertip coordinates (landmark 8)
                    ix = hand_landmarks.landmark[8].x
                    iy = hand_landmarks.landmark[8].y

                    # Convert to screen coordinates
                    screen_x = int(ix * screen_width)
                    screen_y = int(iy * screen_height)

                    # Smooth the cursor movement
                    curr_x = prev_x + (screen_x - prev_x) / smoothening
                    curr_y = prev_y + (screen_y - prev_y) / smoothening
                    try:
                        pyautogui.moveTo(curr_x, curr_y)
                    except Exception:
                        pass
                    prev_x, prev_y = curr_x, curr_y

                    # Check pinch (thumb tip 4 and index tip 8)
                    thumb = hand_landmarks.landmark[4]
                    index = hand_landmarks.landmark[8]
                    dist = math.hypot((thumb.x - index.x) * w, (thumb.y - index.y) * h)

                    if dist < 40:  # pinch threshold in pixels (tweak as needed)
                        # debounce / click detection
                        now = time.time()
                        click_times.append(now)
                        # single click
                        try:
                            pyautogui.click()
                        except Exception:
                            pass
                        # double click detection
                        if len(click_times) >= 2 and (click_times[-1] - click_times[-2]) < 0.5:
                            try:
                                pyautogui.doubleClick()
                            except Exception:
                                pass

                cv2.imshow(window_name, frame)

                key = cv2.waitKey(1)
                if key == 27 or (key & 0xFF) == ord('q'):
                    break

        except KeyboardInterrupt:
            print("Interrupted by user")
        finally:
            try:
                cap.release()
            except Exception:
                pass
            try:
                cv2.destroyAllWindows()
            except Exception:
                pass


if __name__ == '__main__':
    main()