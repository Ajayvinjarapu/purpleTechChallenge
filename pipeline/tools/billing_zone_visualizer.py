import cv2
import numpy as np

from pipeline.config.zones import STORE1_CAM1_ZONES,STORE2_BILLING_ZONE

VIDEO_PATH = r"C:\Users\anish\Downloads\Sukhesh\Purplle\data\Store 2\billing_area.mp4"

cap = cv2.VideoCapture(
    VIDEO_PATH
)

ret, frame = cap.read()

for zone_name, polygon in STORE2_BILLING_ZONE.items():

    pts = np.array(
        polygon,
        np.int32
    )

    cv2.polylines(
        frame,
        [pts],
        True,
        (0,255,0),
        3
    )

    x = pts[:,0].mean().astype(int)
    y = pts[:,1].mean().astype(int)

    cv2.putText(
        frame,
        zone_name,
        (x,y),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,0),
        2
    )

cv2.imshow(
    "Zones",
    frame
)

cv2.waitKey(0)

cap.release()
cv2.destroyAllWindows()