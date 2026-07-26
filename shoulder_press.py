import cv2
import mediapipe as mp
import numpy as np
import time

def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - \
              np.arctan2(a[1]-b[1], a[0]-b[0])

    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cv2.namedWindow('Shoulder Press Tracker', cv2.WINDOW_NORMAL)
cv2.setWindowProperty(
    'Shoulder Press Tracker',
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

counter = 0
stage = "DOWN"
start_time = time.time()
calories = 0
feedback = "Detecting..."
angle_buffer = []
down_start = None

with mp_pose.Pose(min_detection_confidence=0.5,
                  min_tracking_confidence=0.5) as pose:

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False

        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            landmarks = results.pose_landmarks.landmark

            shoulder = [
            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y
        ]

            elbow = [
            landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y
        ]

            wrist = [
            landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y
        ]
           
            angle = calculate_angle(shoulder, elbow, wrist)
           
            angle_buffer.append(angle)

            if len(angle_buffer) > 5:
                angle_buffer.pop(0)

            angle = sum(angle_buffer) / len(angle_buffer)
            

            if angle < 80:
                feedback = "Start Press"

            elif angle > 160 and wrist[1] < shoulder[1]:
                feedback = "Lower Arms"

            elif stage == "UP":
                feedback = "Return to start"

            else:
                feedback = "Push higher"
             

            current_time = time.time()

            if angle < 80:
                if down_start is None:
                     down_start = current_time

                if current_time - down_start > 0.7:
                        stage = "DOWN"

            else:
                    down_start = None

            if (
                angle > 160
                and wrist[1] < shoulder[1]
                and stage == "DOWN"
                ):
                    stage = "UP"
                    counter += 1 
           
                 
           
        except:
            pass

        elapsed_time = int(time.time() - start_time)

        minutes = elapsed_time // 60
        seconds = elapsed_time % 60

        calories = counter * 0.3

        
        cv2.rectangle(image, (0, 0), (230, 240), (128, 0, 128), -1)
        
        cv2.putText(image, 'REPS',
                    (15, 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 0),
                    2)

        cv2.putText(image, str(counter),
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 255),
                    2)
        
        cv2.putText(image,
                    f'Time: {minutes:02}:{seconds:02}',
                    (20, 140),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2)

        cv2.putText(image,
                    f'Calories: {calories:.1f}',
                    (20, 200),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2)

        
        cv2.putText(image, 'STAGE',
                    (120, 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 0),
                    2)

        cv2.putText(image, stage if stage else '',
                    (120, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 255),
                    2)
        
        cv2.putText(image, 'FEEDBACK',
                        (300, 25),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 0),
                        2)

        cv2.putText(image, feedback,
                        (300, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (120, 0, 120),
                        2)

        landmark_style = mp_drawing.DrawingSpec(
            color=(255, 0, 255),
            thickness=2,
            circle_radius=2
        )

        connection_style = mp_drawing.DrawingSpec(
            color=(180, 0, 180),
            thickness=2
        )

        mp_drawing.draw_landmarks(
            image,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS,
            landmark_style,
            connection_style
        )
        cv2.putText(
    image,
    "Press Q to Exit",
    (20, image.shape[0] - 20),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.8,
    (255, 255, 255),
    2
)
        cv2.putText(
    image,
    "Press R to Reset",
    (250, image.shape[0] - 20),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.8,
    (255, 255, 255),
    2
)
        cv2.imshow('Shoulder Press Tracker', image)

        # Exit
        key = cv2.waitKey(10) & 0xFF

        if key == ord('q'):

            summary = np.zeros((500, 700, 3), dtype=np.uint8)

            cv2.putText(summary, "WORKOUT SUMMARY",
                        (150, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.2, (255,255,255), 3)

            cv2.putText(summary, f"Exercise : Shoulder Press",
                        (100,150),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (255,255,255), 2)

            cv2.putText(summary, f"Total Reps : {counter}",
                        (100,220),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (255,255,255), 2)

            cv2.putText(summary,
                        f"Duration : {minutes:02}:{seconds:02}",
                        (100,290),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (255,255,255), 2)

            cv2.putText(summary,
                        f"Calories : {calories:.1f}",
                        (100,360),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (255,255,255), 2)
            cv2.putText(summary,
            "Press Q to Close",
            (220, 450),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,255),
            2)
            cv2.imshow("Workout Summary", summary)

            while True:
                key2 = cv2.waitKey(1) & 0xFF

                if key2 == ord('q'):
                    break

            break

        if key == ord('r'):
            counter = 0
            calories = 0
            start_time = time.time()
cap.release()
cv2.destroyAllWindows()