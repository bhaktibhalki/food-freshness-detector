"""Reads lines from the Arduino (serial) and forwards each reading to the Flask app.
Start app.py first, then run:  python bridge.py --port COM3"""
import argparse
import time

import requests  # pip install requests
import serial    # pip install pyserial

parser = argparse.ArgumentParser()
parser.add_argument("--port", required=True)
parser.add_argument("--url", default="http://127.0.0.1:5000/api/reading")
args = parser.parse_args()

ser = serial.Serial(args.port, 9600, timeout=3)
time.sleep(2)

while True:
    parts = ser.readline().decode(errors="ignore").strip().split(",")
    if len(parts) != 3:
        continue
    try:
        payload = {"gas": int(parts[0]), "temperature": float(parts[1]), "humidity": float(parts[2])}
        r = requests.post(args.url, json=payload, timeout=5)
        print(payload, "->", r.json().get("label"), "alert:", r.json().get("alert"))
    except (ValueError, requests.RequestException) as e:
        print("skipped:", e)
