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

cv2.namedWindow('Squat Counter', cv2.WINDOW_NORMAL)
cv2.setWindowProperty(
    'Squat Counter',
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

counter = 0
stage = "UP"
last_stage = "UP"
prev_angle = 0
down_frames = 0
feedback = "Stand Straight"
start_time = time.time()

perfect_squats = 0
calories = 0
accuracy = 0


with mp_pose.Pose(min_detection_confidence=0.5,
                  min_tracking_confidence=0.5) as pose:

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            break

        # Convert color
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False

        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            landmarks = results.pose_landmarks.landmark

            hip = [
                landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y
            ]

            knee = [
                landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y
            ]

            ankle = [
                landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y
            ]

            angle = calculate_angle(hip, knee, ankle)


            if angle > 170:
                feedback = "Start Squat"

            elif angle < 110:
                feedback = "Stand up"

            elif angle > prev_angle:
                feedback = "Keep Rising"

            else:
                feedback = "Go Lower"

            
            if abs(angle - prev_angle) > 25:
                prev_angle = angle
                continue
            hip_y = hip[1]
            
            
            if angle < 110:

                down_frames += 1

                # Confirm squat only after stable frames
                if down_frames > 5 and last_stage == "UP":
                    stage = "DOWN"
                    last_stage = "DOWN"

            else:
                down_frames = 0


            if angle > 172 and last_stage == "DOWN":

                counter += 1

                if down_frames > 5:
                    perfect_squats += 1

                stage = "UP"
                last_stage = "UP"
        except:
            pass

        elapsed_time = int(time.time() - start_time)

        minutes = elapsed_time // 60
        seconds = elapsed_time % 60

        calories = counter * 0.5

        
        cv2.rectangle(image, (0, 0), (230, 240), (128, 0, 128), -1)
        # Reps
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
        
        # Feedback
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
        cv2.imshow('Squat Counter', image)

        key = cv2.waitKey(10) & 0xFF

        if key == ord('q'):

            summary = np.zeros((500, 700, 3), dtype=np.uint8)

            cv2.putText(summary, "WORKOUT SUMMARY",
                        (150, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.2, (255,255,255), 3)

            cv2.putText(summary, f"Exercise : Squats",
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
            perfect_squats = 0
            calories = 0
            accuracy = 0

            start_time = time.time()
cap.release()
cv2.destroyAllWindows()