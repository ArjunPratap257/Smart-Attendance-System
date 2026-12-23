# Smart Attendance System Using Facial Recognition

**DS Kothari Summer Internship 2026 — Miranda House, University of Delhi**

A low-cost, Raspberry Pi 5-based facial recognition attendance system that identifies registered students from a live camera feed, gives instant hardware feedback (16x2 I2C LCD, LED, and buzzer), prevents same-day duplicate entries, and periodically syncs records to Google Sheets with local CSV fallback.

- **Project Poster:** [Smart_Attendance_System_Poster_A3_final.pdf](./Smart_Attendance_System_Poster_A3_final.pdf)
- **Project Team:** Arjun Pratap Manjhi, Mohd Musab, Tanisha Choudhary (Motilal Nehru College) · Vinod Pateliya (Ramjas College) · Raghavendra Singh (Kirori Mal College)
- **Mentors:** Prof. Monika Tomar, Dr. Bilasini Devi Naorem, Dr. Mallika Verma

## How It Works

1. **Threaded Video & Face Detection (`recognise.py`):** Captures frames from the Raspberry Pi camera (`picamera2`) in the main loop while running InsightFace (`FaceAnalysis`) detection in a background thread so the feed stays responsive.
2. **Identity Classification (`train.py`, `recognise.py`):** Matches detected InsightFace embeddings against a trained linear SVM classifier (`model.pkl`) using a `0.7` confidence threshold (`max_proba > 0.7`).
3. **Duplicate Prevention & Local Logging (`recognise.py`):** Records attendance in `attendance.csv` and blocks duplicate entries for the same person on the same date.
4. **Hardware Confirmation (`recognise.py`, `testingledandbuzzer.py`):** Displays confirmation on a 16x2 I2C LCD (`PCF8574` at address `0x27`, port `1`) and triggers LED/buzzer feedback on GPIO pin `16`.
5. **Google Sheets Sync (`sheets.py`):** Syncs unsynced rows from `attendance.csv` to Google Sheets every `30` seconds and marks them as synced (`yes`).

## Repository Structure

| File | Description |
| --- | --- |
| `register.py` | Captures face images via `picamera2` (`s` to save frame, `q` to quit) into `faces/<name>/`. |
| `train.py` | Extracts InsightFace embeddings from `faces/` and trains a linear SVM saved to `model.pkl`. |
| `recognise.py` | Runs live face recognition, updates `attendance.csv`, drives the I2C LCD & GPIO LED/buzzer, and syncs to Google Sheets. |
| `sheets.py` | Reads unsynced rows from `attendance.csv` and appends them to the configured Google Sheet. |
| `testingledandbuzzer.py` | Simple hardware test script for the 16x2 I2C LCD and GPIO 16 output. |
| `credentials.example.json` | Placeholder template showing the expected Google Cloud service account JSON format. |
| `requirements.txt` | Python dependencies for the project. |
| `Smart_Attendance_System_Poster_A3_final.pdf` | A3 project poster with abstract, architecture flowchart, and circuit diagram. |

## Setup & Usage (Raspberry Pi)

1. **Install system packages and create a virtual environment:**
   ```bash
   sudo apt update && sudo apt install -y python3-picamera2
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure Google Sheets access:**
   - Copy `credentials.example.json` to `credentials.json` and fill in your Google Cloud service account credentials (never commit `credentials.json`).
   - Share your target Google Sheet with the service account's `client_email`.
   - Set `sheet_id` in `sheets.py` to your Google Sheet ID.

3. **Register faces and train the model:**
   ```bash
   python register.py
   python train.py
   ```

4. **Run the attendance system:**
   ```bash
   python recognise.py
   ```
