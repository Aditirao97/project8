import cv2
import mediapipe as mp
import numpy as np
import tkinter as tk
from threading import Thread

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

drawing = False  # To track if writing is active

def air_write():
    global drawing
    cap = cv2.VideoCapture(0)
    canvas = None
    prev_x, prev_y = 0, 0

    while drawing:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        if canvas is None:
            canvas = np.zeros_like(frame)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                x = int(hand_landmarks.landmark[8].x * w)
                y = int(hand_landmarks.landmark[8].y * h)

                if prev_x == 0 and prev_y == 0:
                    prev_x, prev_y = x, y

                cv2.line(canvas, (prev_x, prev_y), (x, y), (255, 255, 255), 5)
                prev_x, prev_y = x, y

                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        else:
            prev_x, prev_y = 0, 0

        combined = cv2.addWeighted(frame, 0.5, canvas, 0.5, 0)
        cv2.imshow("Air Writing", combined)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

def start_writing():
    global drawing
    if not drawing:
        drawing = True
        Thread(target=air_write).start()

def stop_writing():
    global drawing
    drawing = False

root = tk.Tk()
root.title("Air Writing Control")

start_button = tk.Button(root, text="Start Writing", command=start_writing, width=20, height=2, bg="green", fg="white")
start_button.pack(pady=10)

stop_button = tk.Button(root, text="Stop Writing", command=stop_writing, width=20, height=2, bg="red", fg="white")
stop_button.pack(pady=10)

root.mainloop()
