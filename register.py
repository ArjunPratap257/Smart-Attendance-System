import cv2 as cv
import os
from picamera2 import Picamera2

picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"format": 'RGB888', "size": (640, 480)}))
picam2.start()

name = input("Enter your name: ")
os.makedirs(f"faces/{name}", exist_ok=True)
count = 0

while True:
    frame = picam2.capture_array()
    frame = cv.flip(frame, 1)
    cv.imshow('frame', frame)
    key = cv.waitKey(1) & 0xFF
    if key == ord('s'):
        cv.imwrite(f"faces/{name}/{name}_{count}.jpeg", frame)
        count += 1
    if key == ord('q'):
        break

   
picam2.stop()
cv.destroyAllWindows()