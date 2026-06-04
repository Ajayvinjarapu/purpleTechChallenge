import cv2

VIDEO_PATH = r"data/Store 1/CAM 1 - zone.mp4"

points = []


def mouse_callback(event, x, y, flags, param):

    global points

    if event == cv2.EVENT_LBUTTONDOWN:

        points.append((x, y))

        print(f"{x}, {y}")


cap = cv2.VideoCapture(VIDEO_PATH)

ret, frame = cap.read()

clone = frame.copy()

cv2.namedWindow("Calibrator")

cv2.setMouseCallback(
    "Calibrator",
    mouse_callback
)

while True:

    display = clone.copy()

    for pt in points:

        cv2.circle(
            display,
            pt,
            5,
            (0,255,0),
            -1
        )

    if len(points) > 1:

        cv2.polylines(
            display,
            [cv2.UMat(
                cv2.convexHull(
                    cv2.UMat(
                        __import__("numpy").array(points)
                    )
                ).get()
            )],
            True,
            (0,255,0),
            2
        )

    cv2.imshow(
        "Calibrator",
        display
    )

    key = cv2.waitKey(1)

    if key == ord("q"):
        break

print("\nPolygon Coordinates:")
print(points)

cap.release()
cv2.destroyAllWindows()