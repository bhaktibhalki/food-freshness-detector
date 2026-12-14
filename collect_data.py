"""Record labelled sensor readings from the Arduino into data/sensor_data.csv.

Usage (one session per food sample and state):
    python collect_data.py --port COM3 --label fresh --minutes 10
    python collect_data.py --port COM3 --label spoiled --minutes 10

Find your port in Arduino IDE > Tools > Port (e.g. COM3 on Windows).
Collect several sessions of each label, on different days / food items."""
import argparse
import csv
import os
import time
from datetime import datetime

import serial  # pip install pyserial

parser = argparse.ArgumentParser()
parser.add_argument("--port", required=True)
parser.add_argument("--label", required=True, help="e.g. fresh or spoiled")
parser.add_argument("--minutes", type=float, default=10)
parser.add_argument("--out", default="data/sensor_data.csv")
args = parser.parse_args()

os.makedirs(os.path.dirname(args.out), exist_ok=True)
new_file = not os.path.exists(args.out)
session = datetime.now().strftime("%Y%m%d_%H%M%S")
end_time = time.time() + args.minutes * 60

ser = serial.Serial(args.port, 9600, timeout=3)
time.sleep(2)  # Arduino resets when the port opens

with open(args.out, "a", newline="") as f:
    writer = csv.writer(f)
    if new_file:
        writer.writerow(["session", "timestamp", "gas", "temperature", "humidity", "label"])
    count = 0
    while time.time() < end_time:
        line = ser.readline().decode(errors="ignore").strip()
        parts = line.split(",")
        if len(parts) != 3:
            continue
        try:
            gas, temp, hum = int(parts[0]), float(parts[1]), float(parts[2])
        except ValueError:
            continue
        writer.writerow([session, datetime.now().isoformat(timespec="seconds"), gas, temp, hum, args.label])
        f.flush()
        count += 1
        print(f"{count}: gas={gas} temp={temp} hum={hum} label={args.label}")

print(f"Done. Saved {count} readings to {args.out}")
