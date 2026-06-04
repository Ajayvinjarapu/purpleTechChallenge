import cv2

VIDEO_PATH = r"data/Store 2/billing_area.mp4"

cap = cv2.VideoCapture(VIDEO_PATH)

frame_num = 0

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame_num += 1

    if frame_num % 300 == 0:

        cv2.imshow(
            "Billing Inspector",
            frame
        )

        key = cv2.waitKey(0)

        if key == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()