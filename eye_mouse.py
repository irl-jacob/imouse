import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import time

pyautogui.FAILSAFE = False  # disable corner failsafe
pyautogui.PAUSE = 0         # no pause between calls

# Initialize face landmarker
base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    output_face_blendshapes=False,
    output_facial_transformation_matrixes=False,
    num_faces=1
)
detector = vision.FaceLandmarker.create_from_options(options)

cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()
print(f"Screen: {screen_w}x{screen_h}")

# Smoothing buffer — stores last N cursor positions
SMOOTH_N = 5
x_buf = []
y_buf = []

# Sensitivity and calibration
SENSITIVITY_X = 7.0  # Amplify horizontal head movement (increase to reach corners)
SENSITIVITY_Y = 7.0  # Amplify vertical head movement (increase to reach corners)
center_x = None  # Will be set to iris center position on first frame
center_y = None

# Blink state
last_click_time = 0
CLICK_COOLDOWN = 1.0   # seconds between clicks
BLINK_THRESHOLD = 0.004  # vertical distance between landmarks 145 and 159

# Dwell click state
DWELL_TIME = 1.5  # seconds to hover for click
dwell_start_time = None
dwell_position = None
DWELL_RADIUS = 30  # pixels - movement allowed while dwelling

# Click mode: 'blink', 'dwell', or 'off'
CLICK_MODE = 'dwell'  # Default to dwell (more accurate)

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame_h, frame_w = frame.shape[:2]

    # Convert to RGB and create MediaPipe Image
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    # Detect face landmarks
    detection_result = detector.detect(mp_image)

    if detection_result.face_landmarks:
        landmarks = detection_result.face_landmarks[0]

        # CURSOR MOVEMENT
        # Landmark 474 = left iris center (tracks with head movement)
        iris = landmarks[474]

        # Initialize center point on first frame
        if center_x is None:
            center_x = iris.x
            center_y = iris.y

        # Calculate offset from center and amplify with sensitivity
        offset_x = (iris.x - center_x) * SENSITIVITY_X
        offset_y = (iris.y - center_y) * SENSITIVITY_Y

        # Map to screen coordinates (center screen + amplified offset)
        raw_x = (screen_w / 2) + (offset_x * screen_w)
        raw_y = (screen_h / 2) + (offset_y * screen_h)

        # Clamp to screen bounds
        raw_x = max(0, min(screen_w - 1, raw_x))
        raw_y = max(0, min(screen_h - 1, raw_y))

        # Rolling average smoothing
        x_buf.append(raw_x)
        y_buf.append(raw_y)
        if len(x_buf) > SMOOTH_N:
            x_buf.pop(0)
            y_buf.pop(0)
        smooth_x = sum(x_buf) / len(x_buf)
        smooth_y = sum(y_buf) / len(y_buf)

        pyautogui.moveTo(smooth_x, smooth_y)

        # Draw iris dot on debug frame
        ix = int(iris.x * frame_w)
        iy = int(iris.y * frame_h)
        cv2.circle(frame, (ix, iy), 4, (0, 255, 0), -1)

        # CLICK DETECTION
        now = time.time()

        if CLICK_MODE == 'blink':
            # BLINK TO CLICK
            top_lid = landmarks[159]
            bot_lid = landmarks[145]
            dist = abs(bot_lid.y - top_lid.y)

            if dist < BLINK_THRESHOLD and (now - last_click_time) > CLICK_COOLDOWN:
                pyautogui.click()
                last_click_time = now
                cv2.putText(frame, "CLICK", (30, 120),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)

        elif CLICK_MODE == 'dwell':
            # DWELL TO CLICK (hover to click)
            if dwell_start_time is None:
                dwell_start_time = now
                dwell_position = (smooth_x, smooth_y)
            else:
                # Check if cursor moved too much
                dx = abs(smooth_x - dwell_position[0])
                dy = abs(smooth_y - dwell_position[1])
                distance = (dx**2 + dy**2)**0.5

                if distance > DWELL_RADIUS:
                    # Moved, reset dwell
                    dwell_start_time = now
                    dwell_position = (smooth_x, smooth_y)
                else:
                    # Still dwelling
                    dwell_elapsed = now - dwell_start_time

                    if dwell_elapsed >= DWELL_TIME and (now - last_click_time) > CLICK_COOLDOWN:
                        # Click!
                        pyautogui.click()
                        last_click_time = now
                        dwell_start_time = None
                        dwell_position = None
                        cv2.putText(frame, "CLICK", (30, 120),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
                    else:
                        # Draw dwell progress circle (top right corner)
                        progress = dwell_elapsed / DWELL_TIME
                        angle = int(360 * progress)
                        corner_x = frame_w - 60
                        corner_y = 60
                        cv2.circle(frame, (corner_x, corner_y), 30, (100, 100, 100), 2)
                        if angle > 0:
                            cv2.ellipse(frame, (corner_x, corner_y), (30, 30), -90, 0, angle, (0, 255, 0), 3)

        # Debug overlay
        cv2.putText(frame, f"cursor: ({smooth_x:.0f}, {smooth_y:.0f})",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, f"sensitivity: X={SENSITIVITY_X:.1f} Y={SENSITIVITY_Y:.1f}",
                    (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(frame, f"click: {CLICK_MODE.upper()}",
                    (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 150, 255), 2)

        # Controls help
        cv2.putText(frame, "+/- sens | arrows X/Y | C mode | R reset | Q quit",
                    (10, frame_h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    cv2.imshow("Eye Mouse", frame)
    key = cv2.waitKey(1) & 0xFF

    # Sensitivity controls
    if key == ord('q'):
        break
    elif key == ord('+') or key == ord('='):  # Increase both
        SENSITIVITY_X += 0.5
        SENSITIVITY_Y += 0.5
        print(f"Sensitivity increased: X={SENSITIVITY_X:.1f}, Y={SENSITIVITY_Y:.1f}")
    elif key == ord('-') or key == ord('_'):  # Decrease both
        SENSITIVITY_X = max(0.5, SENSITIVITY_X - 0.5)
        SENSITIVITY_Y = max(0.5, SENSITIVITY_Y - 0.5)
        print(f"Sensitivity decreased: X={SENSITIVITY_X:.1f}, Y={SENSITIVITY_Y:.1f}")
    elif key == 82 or key == 0:  # Up arrow (increase Y)
        SENSITIVITY_Y += 0.5
        print(f"Y sensitivity increased: {SENSITIVITY_Y:.1f}")
    elif key == 84 or key == 1:  # Down arrow (decrease Y)
        SENSITIVITY_Y = max(0.5, SENSITIVITY_Y - 0.5)
        print(f"Y sensitivity decreased: {SENSITIVITY_Y:.1f}")
    elif key == 83 or key == 3:  # Right arrow (increase X)
        SENSITIVITY_X += 0.5
        print(f"X sensitivity increased: {SENSITIVITY_X:.1f}")
    elif key == 81 or key == 2:  # Left arrow (decrease X)
        SENSITIVITY_X = max(0.5, SENSITIVITY_X - 0.5)
        print(f"X sensitivity decreased: {SENSITIVITY_X:.1f}")
    elif key == ord('r') or key == ord('R'):  # Reset
        SENSITIVITY_X = 7.0
        SENSITIVITY_Y = 7.0
        center_x = None
        center_y = None
        x_buf.clear()
        y_buf.clear()
        print("Sensitivity reset to defaults (7.0, 7.0) and center recalibrated")
    elif key == ord('c') or key == ord('C'):  # Cycle click mode
        if CLICK_MODE == 'dwell':
            CLICK_MODE = 'blink'
            print("Click mode: BLINK (blink to click)")
        elif CLICK_MODE == 'blink':
            CLICK_MODE = 'off'
            print("Click mode: OFF (cursor only)")
        else:
            CLICK_MODE = 'dwell'
            print("Click mode: DWELL (hover to click)")
        dwell_start_time = None
        dwell_position = None

cam.release()
cv2.destroyAllWindows()
detector.close()
