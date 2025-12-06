import cv2  # type: ignore
import mediapipe as mp  # type: ignore
from pynput.keyboard import Key, Controller  # type: ignore
import time
import math
print("Starting Dr Driving Gesture Control...")
# -------------------- GLOBAL INITIAL SETUP --------------------

keyboard = Controller()
mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands

# Configure MediaPipe Hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Open webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

pTime = 0  # for FPS calculation

# Finger tips indices
FINGER_TIPS = [
    mp_hands.HandLandmark.THUMB_TIP,
    mp_hands.HandLandmark.INDEX_FINGER_TIP,
    mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
    mp_hands.HandLandmark.RING_FINGER_TIP,
    mp_hands.HandLandmark.PINKY_TIP,
]

# Track which keys are currently held down
key_state = {
    "left": False,
    "right": False,
    "accelerate": False,
    "brake": False,
}

# -------------------- HELPER FUNCTIONS --------------------


def count_extended_fingers(landmarks):
    """
    Decide which fingers are extended.
    Return list of 5 booleans: [thumb, index, middle, ring, pinky].
    """
    extended = [False] * 5

    # Thumb: compare tip y with MCP y (simple vertical check)
    if landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP].y < \
       landmarks.landmark[mp_hands.HandLandmark.THUMB_MCP].y:
        extended[0] = True

    # Other fingers: tip above PIP joint (tip.y < pip.y)
    for i in range(1, 5):
        tip_id = FINGER_TIPS[i].value
        pip_id = tip_id - 2
        if landmarks.landmark[tip_id].y < landmarks.landmark[pip_id].y:
            extended[i] = True

    return extended


def classify_gesture(landmarks):
    """
    Calibrated for YOUR angles:
    - Fist -> Brake
    - Open palm -> Accelerate
    - Angle < -100 -> Steer Left
    - Angle > 40   -> Steer Right
    - Otherwise -> Idle
    """

    extended = count_extended_fingers(landmarks)
    num_extended = sum(extended)

    thumb, index, middle, ring, pinky = extended

    # Index fingertip and MCP joint
    tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    mcp = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_MCP]

    dx = tip.x - mcp.x
    dy = tip.y - mcp.y
    angle = math.degrees(math.atan2(dy, dx))

    gesture = {
        "accelerate": False,
        "brake": False,
        "steer_left": False,
        "steer_right": False,
    }

    # 1) Fist -> Brake
    if num_extended == 0:
        gesture["brake"] = True
        return gesture, angle

    # 2) Open palm -> Accelerate
    if num_extended == 5:
        gesture["accelerate"] = True
        return gesture, angle

    # 3) Index-only -> Steering using your real angles
    if index and not thumb and not middle and not ring and not pinky:

        # LEFT = very negative angle
        if angle < -110:
            gesture["steer_left"] = True
            return gesture, angle

        # RIGHT = very positive angle
        if angle > -80:
            gesture["steer_right"] = True
            return gesture, angle

    # Neutral or unrecognized -> Idle
    return gesture, angle

def set_key_state(key_name, should_press, key_code):
    """
    Press or release a key only when the desired state changes.
    This prevents pressing/releasing every frame.
    """
    global key_state

    # Need to hold the key
    if should_press and not key_state[key_name]:
        keyboard.press(key_code)
        key_state[key_name] = True

    # Need to release the key
    elif not should_press and key_state[key_name]:
        keyboard.release(key_code)
        key_state[key_name] = False


# -------------------- MAIN LOOP --------------------

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    # Mirror effect
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape

    # Convert to RGB for MediaPipe
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    current_action_text = "Idle"
    angle_display = 0

    # Default desired actions
    desired = {
        "accelerate": False,
        "brake": False,
        "steer_left": False,
        "steer_right": False,
    }

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]

        # Draw landmarks
        mp_drawing.draw_landmarks(
            frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
        )

        # Classify gesture + get angle
        desired, angle_display = classify_gesture(hand_landmarks)

        # UI text
        if desired["brake"]:
            current_action_text = "Brake"
        elif desired["accelerate"]:
            current_action_text = "Accelerate"
        elif desired["steer_left"]:
            current_action_text = "Steer Left"
        elif desired["steer_right"]:
            current_action_text = "Steer Right"
        else:
            current_action_text = "Idle"

    # -------- Apply actions to keyboard (continuous control) --------
    set_key_state("accelerate", desired["accelerate"], Key.up)
    set_key_state("brake", desired["brake"], Key.down)
    set_key_state("left", desired["steer_left"], Key.left)
    set_key_state("right", desired["steer_right"], Key.right)

    # -------- Display FPS, Action, Angle --------
    cTime = time.time()
    fps = 1 / (cTime - pTime) if pTime != 0 else 0
    pTime = cTime

    cv2.putText(frame, f'FPS: {int(fps)}', (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)

    cv2.putText(frame, f'Action: {current_action_text}', (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.putText(frame, f'Angle: {int(angle_display)} deg', (10, 110),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

    cv2.imshow('Dr Driving Gesture Control', frame)

    # Press 'q' to quit
    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

# -------------------- CLEANUP --------------------

for key_name in key_state:
    if key_state[key_name]:
        if key_name == "left":
            keyboard.release(Key.left)
        elif key_name == "right":
            keyboard.release(Key.right)
        elif key_name == "accelerate":
            keyboard.release(Key.up)
        elif key_name == "brake":
            keyboard.release(Key.down)

cap.release()
cv2.destroyAllWindows()
