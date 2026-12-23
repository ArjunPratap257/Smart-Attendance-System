import cv2 as cv
from insightface.app import FaceAnalysis
import pickle
import threading
import time
from picamera2 import Picamera2
import csv
import os
from datetime import datetime
import time
from RPLCD.i2c import CharLCD
from time import sleep
from gpiozero import LED
led=LED(16)
import signal
import sys

def handle_shutdown(signum, frame):
    global running
    running = False

signal.signal(signal.SIGTERM, handle_shutdown)

from sheets import sync_to_sheets

lcd = CharLCD(
    i2c_expander='PCF8574',
    address=0x27,
    port=1,
    cols=16,
    rows=2
)


csv_file_path = "attendance.csv"
def mark_attendance(name):
    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now().strftime("%H:%M:%S")
    if os.path.exists(csv_file_path):
        with open(csv_file_path, "r", newline="") as f:
            for row in csv.reader(f):
                if len(row) >= 2 and row[0] == name and row[1] == today:
                    return False
    with open(csv_file_path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, today, now, "no"])
    return True

picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"format": 'RGB888', "size": (640, 480)}))
picam2.start()

cap = cv.VideoCapture(0)
app = FaceAnalysis()
app.prepare(ctx_id=0, det_size=(320, 320))

with open("model.pkl", "rb") as f:
    svm = pickle.load(f)

def detect_faces():
    global latest_frame, faces, running, detect_frame
    while running:
        time.sleep(0.1)
        with lock:
            if latest_frame is not None:
                detect_frame = latest_frame.copy()
            else:
                continue
            if detect_frame is not None:
                faces = app.get(detect_frame)

latest_frame = None
faces = []
running = True
detect_frame = None
lock = threading.Lock()
last_displayed_name = None
name_queue = []
queue_index = 0
last_switch_time = time.time()
switch_interval = 2
last_sync_time = time.time()
sync_interval = 30  # seconds between syncs

detection_thread = threading.Thread(target=detect_faces, daemon=True)
detection_thread.start()

while True:
    frame = picam2.capture_array()
    #success, frame = cap.read()
    #if not success:
    #    continue
    frame = cv.flip(frame, 1)

    with lock:
        latest_frame = frame
    current_names = []
    for face in faces:
        bbox = face.bbox.astype(int)
        proba = svm.predict_proba([face.embedding])[0]
        max_proba = max(proba)
        name = svm.predict([face.embedding])[0] if max_proba > 0.7 else "Unknown"
        if name != "Unknown":
            mark_attendance(name)
            current_names.append(name)
        cv.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (255, 255, 255), 2)
        cv.putText(frame, name, (bbox[0], bbox[1] - 10), cv.FONT_HERSHEY_SIMPLEX, 0.8, (125, 156, 189), 2)

    if current_names:
        name_queue = current_names
    else:
        name_queue = []
    if name_queue:
        if time.time() - last_switch_time > switch_interval:
            queue_index = (queue_index + 1) % len(name_queue)
            last_switch_time = time.time()

        if queue_index >= len(name_queue):
            queue_index = 0

        display_name = name_queue[queue_index]
        status=mark_attendance(display_name)
        if status:
            print(status)
            message=f"{display_name}\nPresent Marked"
            lcd.clear()
            lcd.cursor_pos=(0,0)
            lcd.write_string(display_name)
            lcd.cursor_pos=(1,0)
            lcd.write_string("Present Marked")
            led.on()
            time.sleep(2)
            led.off()
        else:
            message=f"{display_name}\nPresent Marked"
        

        if message != last_displayed_name:
            lcd.clear()
            lcd.cursor_pos=(0,0)
            lcd.write_string(display_name)
            lcd.cursor_pos=(1,0)
            lcd.write_string("Present Marked")
            
    if time.time() - last_sync_time > sync_interval:
        sync_to_sheets()
        last_sync_time = time.time()
    #cv.imshow("app",frame)
    #if cv.waitKey(1) & 0xFF == ord("q"):
        #running = False
        #break
    if not running:
        break
    
sync_to_sheets()
picam2.stop()
cap.release()