import cv2
import numpy as np
import subprocess

cv2.namedWindow('AI Exercise Detection', cv2.WINDOW_NORMAL)

cv2.setWindowProperty(
    'AI Exercise Detection',
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

while True:

    home = np.zeros((1080, 1920, 3), dtype=np.uint8)
    home[:] = (50, 0, 50)

    h, w, _ = home.shape

    title = "AI EXERCISE DETECTION"

    (text_w, text_h), _ = cv2.getTextSize(
        title,
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        4
    )

    cv2.putText(
        home,
        title,
        ((w - text_w) // 2, 180),
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        (255, 255, 255),
        4
    )

    button_width = 600
    button_height = 120

    left = (w - button_width) // 2
    right = left + button_width

    cv2.rectangle(
        home,
        (left, 280),
        (right, 400),
        (128, 0, 128),
        -1
    )

    cv2.putText(
        home,
        "SHOULDER PRESS (P)",
        (left + 40, 355),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.1,
        (255, 255, 255),
        3
    )

    cv2.rectangle(
        home,
        (left, 450),
        (right, 570),
        (128, 0, 128),
        -1
    )

    cv2.putText(
        home,
        "SQUAT (S)",
        (left + 170, 525),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )

    # ---------------- BICEP CURL ----------------
    cv2.rectangle(
        home,
        (left, 620),
        (right, 740),
        (128, 0, 128),
        -1
    )

    cv2.putText(
        home,
        "BICEP CURL (B)",
        (left + 120, 695),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )

    cv2.rectangle(
        home,
        (left, 790),
        (right, 910),
        (80, 0, 80),
        -1
    )

    cv2.putText(
        home,
        "EXIT (Q)",
        (left + 180, 865),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255, 255, 255),
        3
    )

    cv2.putText(
        home,
        "Press P, S, B or Q",
        ((w - 280) // 2, 980),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2
    )

    cv2.imshow("AI Exercise Detection", home)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('p'):
        cv2.destroyAllWindows()
        subprocess.run(["python", "shoulder_press.py"])

        cv2.namedWindow('AI Exercise Detection', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(
            'AI Exercise Detection',
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN
        )

    elif key == ord('s'):
        cv2.destroyAllWindows()
        subprocess.run(["python", "squat_counter.py"])

        cv2.namedWindow('AI Exercise Detection', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(
            'AI Exercise Detection',
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN
        )

    elif key == ord('b'):
        cv2.destroyAllWindows()
        subprocess.run(["python", "bicep_curl.py"])

        cv2.namedWindow('AI Exercise Detection', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(
            'AI Exercise Detection',
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN
        )

    elif key == ord('q'):
        break

cv2.destroyAllWindows()